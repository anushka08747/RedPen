"""Download the public evaluation dataset from Mendeley Data and prepare it for RedPen's evaluation scripts.

Dataset: Dinesh K P, "A Dataset of Digitized Student Examination Papers, Answer Keys, and Manual
Evaluations for Automated Grading Research", Mendeley Data, V1, 2026. doi:10.17632/sf3kvjwknt.1
Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

The dataset is NOT stored in this repository. This script fetches it into demo/real-dataset/data/
(gitignored) and builds the same model inputs used for the results in docs/TESTING.md:

  data/Question.txt, answerkey.txt, Teacher_manual_marks_Anonymized.csv, ...   root files
  data/Student_Pdf/Student_N.pdf             50 uncorrected scanned answer sheets
  data/Corrected_Pdf/Student_N.pdf           50 teacher-marked sheets (only with --corrected)
  data/Student_Images/<id>/page_N.jpg        every page at scan size + manifest.json (ink per page)
  data/Student_Images_1024/<id>/page_N.jpg   model input: <=1024 px, top 10% of page 1 (name/ID) masked

Usage:  pip install pymupdf
        python scripts/fetch_eval_dataset.py [--corrected] [--out demo/real-dataset/data]
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request

import pymupdf

DATASET = "sf3kvjwknt"
VERSION = 1
API = "https://data.mendeley.com/public-api/datasets"
UA = {"User-Agent": "redpen-eval-fetch/1.0"}
HEADER_MASK = 0.10  # same strip the app and make_synthetic_sheets.py mask on page 1
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def download(url, dest, size):
    if os.path.exists(dest) and os.path.getsize(dest) == size:
        return False
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, open(dest + ".part", "wb") as f:
                while chunk := r.read(1 << 16):
                    f.write(chunk)
            os.replace(dest + ".part", dest)
            return True
        except OSError as e:
            if attempt == 2:
                raise
            print(f"  retrying {os.path.basename(dest)} ({e})")
            time.sleep(2 * (attempt + 1))


def fetch(out, corrected):
    meta = get_json(f"{API}/{DATASET}?version={VERSION}")
    print(f"{meta['name']}\nDOI {meta['doi']['id']} · licence {meta['data_licence']['short_name']}\n")
    folders = {f["name"]: f["id"] for f in get_json(f"{API}/{DATASET}/folders/{VERSION}")}
    wanted = [("", "root")] + [("Student_Pdf", folders["Student_Pdf"])]
    if corrected:
        wanted.append(("Corrected_Pdf", folders["Corrected_Pdf"]))
    for sub, fid in wanted:
        files = get_json(f"{API}/{DATASET}/files?folder_id={fid}&version={VERSION}")
        print(f"{sub or 'root'}: {len(files)} files")
        for f in files:
            dest = os.path.join(out, sub, f["filename"])
            if download(f["content_details"]["download_url"], dest, f["size"]):
                print(f"  {os.path.join(sub, f['filename'])}")


def ink_share(page):
    """Share of blue-ink pixels on a small thumbnail; used to skip blank back pages."""
    t = page.get_pixmap(dpi=12)
    s, n, ink = t.samples, t.n, 0
    for k in range(0, len(s), n):
        r, g, b = s[k], s[k + 1], s[k + 2]
        if b > r + 35 and b > g + 15 and r < 170:
            ink += 1
    return round(ink / (t.width * t.height), 4)


def build_images(out):
    src = os.path.join(out, "Student_Pdf")
    full = os.path.join(out, "Student_Images")
    small = os.path.join(out, "Student_Images_1024")
    pdfs = sorted((f for f in os.listdir(src) if f.lower().endswith(".pdf")), key=lambda f: int(re.findall(r"\d+", f)[0]))
    manifest = {}
    for f in pdfs:
        sid = f[:-4]
        os.makedirs(os.path.join(full, sid), exist_ok=True)
        os.makedirs(os.path.join(small, sid), exist_ok=True)
        pages = []
        for i, page in enumerate(pymupdf.open(os.path.join(src, f))):
            name = f"page_{i + 1}.jpg"
            pix = page.get_pixmap(dpi=72)  # native scan size (about 1785 x 2525)
            pix.save(os.path.join(full, sid, name), jpg_quality=88)
            # model input: <=1024 px long side; mask the name/ID strip on page 1
            scale = 1024 / max(pix.width, pix.height)
            doc = pymupdf.open()
            p = doc.new_page(width=pix.width * scale, height=pix.height * scale)
            p.insert_image(p.rect, filename=os.path.join(full, sid, name))
            if i == 0:
                p.draw_rect(pymupdf.Rect(0, 0, p.rect.width, p.rect.height * HEADER_MASK), color=None, fill=(0, 0, 0))
            p.get_pixmap(dpi=72).save(os.path.join(small, sid, name), jpg_quality=85)
            pages.append({"file": f"{sid}/{name}", "w": pix.width, "h": pix.height, "ink": ink_share(page)})
        manifest[sid] = pages
        print(f"  {sid}: {len(pages)} pages")
    for d in (full, small):
        json.dump(manifest, open(os.path.join(d, "manifest.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "demo", "real-dataset", "data"))
    ap.add_argument("--corrected", action="store_true", help="also download the 50 teacher-marked PDFs (about 87 MB more)")
    ap.add_argument("--skip-download", action="store_true", help="only rebuild the images from data/Student_Pdf")
    a = ap.parse_args()
    if not a.skip_download:
        fetch(a.out, a.corrected)
    print("\nBuilding model-input images")
    build_images(a.out)
    print(f"\nDone: {a.out}")


if __name__ == "__main__":
    sys.exit(main())
