# Real evaluation dataset

RedPen's accuracy on real handwriting was measured on a public research dataset of 50 university Data Science exam scripts with item-level teacher marks. The results are in [`docs/TESTING.md`](../../docs/TESTING.md).

The dataset is **not stored in this repository**, because it contains real students' handwriting, and its CSV of multiple-choice answers lists real names and university ID numbers. Instead, one script downloads it from Mendeley Data and rebuilds the exact images we evaluated on.

## Source and licence

> Dinesh K P (2026). *A Dataset of Digitized Student Examination Papers, Answer Keys, and Manual Evaluations for Automated Grading Research.* Mendeley Data, V1. https://doi.org/10.17632/sf3kvjwknt.1

- **Page:** https://data.mendeley.com/datasets/sf3kvjwknt/1
- **Licence:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Contents:** 20 multiple-choice questions (1 mark each) and 15 short-answer questions (2 marks each), 50 marks in total. It includes the question paper (`Question.txt`), the answer key (`answerkey.txt`), 50 scanned uncorrected answer sheets, 50 teacher-marked sheets, and item-level teacher marks (`Teacher_manual_marks_Anonymized.csv`).

The dataset's author is not affiliated with RedPen and has not endorsed it.

## Get it

```bash
pip install pymupdf
python scripts/fetch_eval_dataset.py              # about 87 MB; add --corrected for the teacher-marked PDFs
```

This creates `demo/real-dataset/data/` (gitignored):

| Path | What it is |
|---|---|
| `Question.txt`, `answerkey.txt`, `Teacher_manual_marks_Anonymized.csv`, ... | The dataset's root files, unchanged |
| `Student_Pdf/Student_N.pdf` | The 50 scanned answer sheets, unchanged |
| `Student_Images/Student_N/page_N.jpg` | Every page at scan size, plus `manifest.json` with each page's share of blue ink (used to skip blank back pages) |
| `Student_Images_1024/Student_N/page_N.jpg` | **The model input:** each page scaled so its long side is 1024 px, with the top 10% of page 1 (the name and ID area) blacked out, as the app does before any model sees a sheet |

**Our changes to the original data** (as CC BY asks us to indicate): pages are rendered to JPEG, scaled down and partly masked as described above. Nothing else is altered. The rebuilt `Student_Images_1024` is byte-identical to the 200 pages used for the published results.

## Reproduce the measurements

The evaluation scripts call the cloud model through Firebase AI Logic, so they need `app/.env.local` with your Firebase config and a registered App Check debug token (see the main [README](../../README.md#run-it-yourself)). Run from `app/`:

```bash
# 1. Draft an answer key from the dataset's question paper (public material), with the teacher's key as a hint
npx tsx scripts/eval/scheme.ts ../demo/real-dataset/data/Question.txt ../demo/syllabus-data-science-unit1.txt \
  ../demo/real-dataset/scheme.json ../demo/real-dataset/data/answerkey.txt

# 2. Read and mark all 50 students; compare with the teacher's marks
npx tsx scripts/eval/handwriting.ts ../demo/real-dataset/data ../demo/real-dataset/scheme.json 50 4

# 3. Lenient marking on the first 10 students
STYLE=lenient npx tsx scripts/eval/handwriting.ts ../demo/real-dataset/data ../demo/real-dataset/scheme.json 10 4
```

Results are written to `demo/real-dataset/data/eval-results/`, with a summary that matches the tables in `docs/TESTING.md` (model output can vary slightly between runs).

To run the on-device version in Chrome with Gemini Nano, start the app with `npm run dev` and open `#/eval`.

## Privacy

- Only the anonymised marks file (`Student_1`, `Anonymous_1`, ...) is used by our scripts. `Student_MCQ.csv` from the dataset contains real names and ID numbers and is never read.
- During evaluation, masked page images were sent to Gemini through Firebase AI Logic. In the app itself, student sheets are read on the laptop by Gemini Nano.
- No text, image, name or mark from this dataset appears in the app or the demo class. The demo video shows one handwritten page in its opening, credited on screen, with the name and ID removed.
