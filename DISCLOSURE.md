# Disclosure

## Original work

RedPen was written from scratch. No code is reused from other projects.

Some design patterns were inspired by public hackathon write-ups, with no code copied:
- requiring every AI-extracted fact to trace back to the source text, which here is the evidence verifier;
- showing where each AI call ran, with no silent fallback between device and cloud.

## AI assistance

The code, documentation and demo content were written with the help of an AI coding assistant, under the developer's direction and review. The app's own AI features use Firebase AI Logic: Gemini Nano on-device, and Gemini in the cloud for public material only.

## Third-party software

The project uses open-source packages listed in `app/package.json`: React, Vite, Firebase JS SDK, idb, pdf.js, Vitest and fast-check. Each is used under its own license. The fonts are DM Sans and Caveat (Google Fonts, SIL Open Font License).

The interface's visual style (rounded cards, pill buttons, red-pen marks) is original to RedPen. No third-party branding, logos or assets are used.

## Data

**Demo content is original or fictional.** This covers:
- the Data Science question paper, answer key and syllabus in `demo/paper/` and `app/public/demo/`;
- the four handwritten answer sheets, whose answers were written by the developer and rendered in handwriting fonts by `scripts/make_synthetic_sheets.py`;
- every student name, roll number and school;
- the extra subject tests and pre-marked results, which are generated deterministically in `app/src/data/seed*.ts`.

**Evaluation dataset (not included).** Accuracy on real handwriting was measured locally on a public research dataset: Dinesh K P (2026), "A Dataset of Digitized Student Examination Papers, Answer Keys, and Manual Evaluations for Automated Grading Research", Mendeley Data, V1, https://doi.org/10.17632/sf3kvjwknt.1, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It has 50 scanned university Data Science exam scripts with item-level teacher marks. The author is not affiliated with RedPen and has not endorsed it.
- The dataset is **not redistributed**, because it contains real students' handwriting, names and ID numbers. [`scripts/fetch_eval_dataset.py`](scripts/fetch_eval_dataset.py) downloads it from Mendeley into a gitignored folder and rebuilds the exact model inputs we used; see [`demo/real-dataset/README.md`](demo/real-dataset/README.md). No student text, image, name or mark from it appears in this repo or the app.
- **One exception, in the video only:** the opening shows one handwritten page from the dataset as an example answer sheet, credited on screen. We cropped and cleaned the page and removed the show-through of the student's name and ID. "Meera" and her score are fictional and do not describe the student who wrote it.

**Demo video.** The voiceover and the illustration of the teacher were generated with Gemini. The app scenes are recordings of RedPen, with waiting time shortened.
- Only aggregate measurements are reported, in `docs/TESTING.md`.
- During evaluation, sheet images were sent to the Gemini API through Firebase AI Logic, with the name area masked.

**No real student data, secrets or personal information** are included. Firebase web config values are public identifiers. The App Check debug token is local-only and gitignored, and production builds blank it.
