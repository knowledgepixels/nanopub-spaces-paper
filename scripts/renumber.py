#!/usr/bin/env python3
"""Renumber the references, and the in-text numbers of tables, figures and listings.

The reference list in index.html is kept in alphabetical order by hand. This script
numbers its entries by position (ref-1, ref-2, ...) and rewrites every citation link
<a class="ref" href="#ref-...">...</a> to match. A new reference can therefore be added
with any id (e.g. ref-smith) and cited with any link text.

It also sets the number in every link of the form <a href="#ID">Table N</a>,
<a href="#ID">Fig. N</a> and <a href="#ID">Listing N</a> to the position of the element
with that id among the tables, figures, or listings of the document.

Numbers in running text that are not links are left alone.

    python3 scripts/renumber.py            # rewrites index.html in place
"""
import pathlib
import re
import sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "index.html")
html = path.read_text(encoding="utf-8")

# References
ref_ids = re.findall(r'<li id="ref-([^"]+)" property="schema:citation">', html)
new_number = {old: str(i) for i, old in enumerate(ref_ids, 1)}
cited = set()


def cite(m):
    old = m.group(1)
    if old not in new_number:
        sys.exit(f"citation of unknown reference: ref-{old}")
    cited.add(old)
    n = new_number[old]
    return f'<a class="ref" href="#ref-{n}">{n}</a>'


html = re.sub(r'<a class="ref" href="#ref-([^"]+)">[^<]*</a>', cite, html)
html = re.sub(r'<li id="ref-([^"]+)" property="schema:citation">',
              lambda m: f'<li id="ref-{new_number[m.group(1)]}" property="schema:citation">', html)
for old in ref_ids:
    if old not in cited:
        print(f"not cited: reference {new_number[old]} (was ref-{old})")

# Tables, figures, listings
tables = re.findall(r'<table id="([^"]+)"', html)
figures, listings = [], []
for m in re.finditer(r'<figure\b([^>]*)>', html):
    attrs = m.group(1)
    fid = re.search(r'id="([^"]+)"', attrs)
    if not fid:
        continue
    (listings if re.search(r'class="[^"]*\blisting\b', attrs) else figures).append(fid.group(1))
position = {}
for label, ids in (("Table", tables), ("Fig.", figures), ("Listing", listings)):
    for i, element_id in enumerate(ids, 1):
        position[element_id] = (label, i)


def link(m):
    element_id, label = m.group(1), m.group(2)
    if element_id not in position:
        return m.group(0)
    return f'<a href="#{element_id}">{position[element_id][0]} {position[element_id][1]}</a>'


html = re.sub(r'<a href="#([^"]+)">(Table|Fig\.|Listing)(?:\s|&nbsp;)\d+</a>', link, html)
path.write_text(html, encoding="utf-8")
print(f"{len(ref_ids)} references, {len(tables)} tables, {len(figures)} figures, {len(listings)} listings")
for element_id, (label, i) in position.items():
    print(f"  {label} {i}: {element_id}")
