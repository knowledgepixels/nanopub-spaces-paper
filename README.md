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
- **`supplement.md`**: details of the evaluation that the paper gives only in summary (the full replay experiment with its table, and the longer versions of Sections 6.2 to 6.4). It belongs to the supplemental material.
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
  - `renumber.py`: numbers the references by their position in the list and rewrites all citations, and sets the numbers in the links to tables, figures and listings. Run it after adding or moving any of these.
  - `make-space-figure.py`: writes `media/images/space-page.png`, the screenshot of the page of the example Space (Fig. 2) with numbered marks. It takes the screenshot from the live page with `capture-page.mjs`, keeps the part down to the first rows of the agenda, and can cover a name with `--mask "name"` (such names are not stored in the script). Needs Node 22 or later, Chrome and Pillow.
  - `capture-page.mjs`: captures a web page with headless Chrome as a PNG, together with a JSON file that holds the position of every text and image on it.
- **`analysis/`**: the scripts and snapshot data behind the counts in the paper.
  - `fetch_snapshot.py`: queries the `spaces` repository of one Nanopub Query instance and writes the results to `analysis/data/<date>/`, together with the instance's version, load counter and checksum (`instance.json`).
  - `export_experiment_input.sh`: exports everything the authority resolver reads (extracted records, their load data, the trust state, the introductions) and the state it derived, to `data/<date>/experiment/`. This is the input of the replay experiment and of `analyze_snapshot.py`.
  - `fetch_layers.py`: fetches the views, view displays, templates, queries, and retractions from the `full` repository, to `data/<date>/layers/`.
  - `analyze_snapshot.py <folder> [agent IRI ...]`: the numbers of Sections 6.1, 6.3 and 6.4 (`analysis-results.json`, `analysis-report.md`, `spaces.csv`, `funnel-unrecognized.csv`, `growth.csv`). Agent IRIs given after the folder are treated as one group, for which the admin shares are reported. The paper's figures about the authors come from a run with their three identifiers, which are not stored in the scripts.
  - `analyze_layers.py <folder>`: the numbers of Section 6.2 (`layers-results.json`, `layers-report.md`). Run it after `analyze_snapshot.py`, as it reads `spaces.csv`.
  - `make_growth_figure.py <folder>`: draws `figures/growth.svg`.
  - `compare_instances.py`: fetches the state graph of several instances and compares them triple by triple, to `data/<date>/instances-<time>/`.
  - `data/`: the fetched snapshots, one folder per date. The numbers in the paper are from `data/2026-12-15/`; the replay experiment uses the export in `data/2026-12-14/experiment/`.

## Authoring conventions

- **Anonymization.** `<body class="anonymize">` hides the author block and any `#acknowledgements` section, on screen and in the PDF. Remove the class for the camera-ready version. The switch only hides: the authors remain in the HTML source and appear in `paper.rtf`, so submit the PDF.
- **Draft marks.** `<mark class="todo">…</mark>` and `<mark class="note">…</mark>` render as highlighted remarks. The open points of a section are collected in a `<ul class="todo-list">` with one `mark.todo` per item. The class `hide-drafts` on `<body>` hides them all, on screen, in the PDF, and in the RTF; it is set at present, and removing it shows them again. Unlink `draft.css` only for the camera-ready version, since the anonymization switch lives there too.
- Section, figure, table and listing numbers come from CSS counters. In-text references such as "Section 4" or "Table 1" are typed by hand and link to the element's `id`. For tables, figures and listings, `scripts/renumber.py` sets the numbers in these links from the order of the elements. Section references, and numbers that are not links, have to be updated by hand.
- Citations are written as `[<a class="ref" href="#ref-N">N</a>]`, and the reference list is ordered alphabetically. To add a reference, insert it at its place in the list with any id (such as `ref-smith`), cite it with that id, and run `scripts/renumber.py`, which renumbers the list and all citations.
- Counts of Spaces, agents and role grants are dated and come from `analysis/data/`. When the snapshot is refreshed, update the numbers in the abstract and in the evaluation section.
