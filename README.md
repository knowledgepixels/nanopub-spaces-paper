# Nanopub Spaces Paper

LNCS-style paper for the ESWC 2027 Research Track on Spaces: decentralized and open community structures in which structure, membership, presentation, and content are all published as nanopublications. It builds on the ISWC 2026 paper in [nanopub-ecosystem-paper](https://github.com/knowledgepixels/nanopub-ecosystem-paper) and follows its setup. The manuscript is written in [dokieli](https://dokie.li/), as a single HTML file that is also the rendered article.

## Submission constraints

Read from the [ESWC 2027 site](https://2027.eswc-conferences.org/) on 2026-11-25:

- Abstract due 2026-12-10, full paper due 2026-12-17 (23:59 AoE). Notification 2027-02-19.
- 15 pages in LNCS style, not counting references, acknowledgements, the generative AI statement and the supplemental material statement.
- **Double-anonymous.** Own work is cited in the third person, the supplemental material is linked anonymously, and no non-anonymized preprint may be posted until notification. So do not make this repository or its rendered page public before then.
- A Supplemental Material Statement is required.

## Top-level layout

- **`index.html`**: the paper itself, always the latest version. Open it in a browser to read it, and edit it in dokieli to write.
- **`paper.pdf`**: `index.html` rendered to PDF by `scripts/make-pdf.sh`.
- **`paper.rtf`**: `index.html` rendered to RTF by `scripts/make-rtf.sh`, for co-authors who want Word.
- **`README.md`**: this file.
- **`.gitignore`**: local ignore rules. `local/` is ignored and meant for working material such as reviews and submission forms.

## Folders

- **`media/`**: assets used to render `index.html`.
  - `css/`: `lncs.css` (the default style), `acm.css` (an alternate style that dokieli can switch to), and `draft.css` (draft marks and the anonymization switch, see below).
  - `fonts/`: the Computer Modern Unicode fonts that the stylesheets use.
  - `images/`: the figures (none yet).
- **`scripts/`**: build scripts. Both need Chrome, plus network access to load dokieli from dokie.li. The RTF script also needs `pandoc` and ImageMagick (`convert`).
  - `make-pdf.sh`: writes `paper.pdf` (A4).
  - `make-rtf.sh`: writes `paper.rtf`.
- **`analysis/`**: the scripts and snapshot data behind the counts in the paper.
  - `fetch_snapshot.py`: queries the `spaces` repository of one Nanopub Query instance and writes the results to `analysis/data/<date>/`, together with the instance's version, load counter and checksum (`instance.json`).
  - `data/`: the fetched snapshots, one folder per date.

## Authoring conventions

- **Anonymization.** `<body class="anonymize">` hides the author block and any `#acknowledgements` section, on screen and in the PDF. Remove the class for the camera-ready version. The switch only hides: the authors remain in the HTML source and appear in `paper.rtf`, so submit the PDF.
- **Draft marks.** `<mark class="todo">…</mark>` and `<mark class="note">…</mark>` render as highlighted remarks. The open points of a section are collected in a `<ul class="todo-list">` with one `mark.todo` per item. Adding the class `hide-drafts` to `<body>` hides them all, to preview the paper without them. Unlink `draft.css` only for the camera-ready version, since the anonymization switch lives there too.
- Section, figure and table numbers come from CSS counters. In-text references such as "Section 4" or "Table 1" are typed by hand and link to the element's `id`. If you reorder anything, update those references too.
- Citations are written as `[<a class="ref" href="#ref-N">N</a>]`, and the reference list is ordered alphabetically. Adding a reference therefore means renumbering the later ones and their citations.
- Counts of Spaces, agents and role grants are dated and come from `analysis/data/`. When the snapshot is refreshed, update the numbers in the abstract and in the evaluation section.
