#!/usr/bin/env python3
"""Screenshot of the page of the example Space, with numbered marks.

    scripts/make-space-figure.py [--mask NAME ...] [--out media/images/space-page.png]

Captures the page with scripts/capture-page.mjs, keeps the part from the top down to the
first rows of the agenda (or to its end, if it is shorter), and draws numbered marks next to the parts that the paper
refers to. Every occurrence of a name given with --mask is covered by a grey box,
together with the picture in front of it. Such names are given on the command line and
are not stored here.

Needs Node 22 or later, Chrome or Chromium, and Pillow.
"""
import argparse
import json
import pathlib
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

REPO = pathlib.Path(__file__).resolve().parent.parent
URL = "https://nanodash.knowledgepixels.com/space?id=https://w3id.org/spaces/nanopub/nanosessions/session34"
WIDTH = 1300          # CSS pixels of the browser window
SCALE = 2             # device pixels per CSS pixel
ROWS = 2              # rows of the agenda to keep
MARK_COLOUR = (201, 60, 20)
MASK_COLOUR = (150, 150, 150)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# number, text of the element that the mark follows, its tag, and the distance from the text
MARKS = [
    (1, "#34", "span", 16),
    (2, "Info", "h4", 44),
    (3, "Admins:", "a", 16),
    (4, "Participants", "h4", 44),
    (5, "Speakers", "h4", 44),
    (6, "Agenda", "h4", 44),
]


def find(boxes, text, tag=None, first=True):
    hits = [b for b in boxes if b.get("text") == text and (tag is None or b["tag"] == tag)]
    if not hits:
        raise SystemExit(f'The page has no element with the text "{text}"; it may have changed.')
    return hits[0] if first else hits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mask", action="append", default=[], help="a name to cover (repeatable)")
    parser.add_argument("--out", default=str(REPO / "media" / "images" / "space-page.png"))
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        png, meta = f"{tmp}/page.png", f"{tmp}/page.json"
        subprocess.run(["node", str(REPO / "scripts" / "capture-page.mjs"), URL, png, meta,
                        str(WIDTH), str(SCALE)], check=True)
        page = Image.open(png).convert("RGB")
        boxes = json.load(open(meta, encoding="utf-8"))["boxes"]

    # The part to keep, as a range of y in CSS pixels.
    top = find(boxes, "#34", "span")["y"] - 16
    heading = find(boxes, "Agenda", "h4")
    rows = sorted(b["y"] for b in boxes
                  if b["tag"] == "a" and b["x"] < 40 and "text" in b and b["y"] > heading["y"] + 60)
    bottom = rows[ROWS] - 8 if len(rows) > ROWS else page.height / SCALE
    # An agenda with fewer rows ends before the heading of the next view.
    later = [h["y"] for h in boxes if h["tag"] == "h4" and h["y"] > heading["y"] + 60]
    if later:
        bottom = min(bottom, min(later) - 45)

    draw = ImageDraw.Draw(page)

    # Cover the names, and the picture in front of a name in a list of agents.
    masked = 0
    for name in args.mask:
        for b in find(boxes, name, first=False):
            draw.rectangle([SCALE * (b["x"] - 2), SCALE * (b["y"] - 1),
                            SCALE * (b["x"] + b["w"] + 2), SCALE * (b["y"] + b["h"] + 1)], fill=MASK_COLOUR)
            masked += 1
            for img in boxes:
                if "img" in img and abs((img["y"] + img["h"] / 2) - (b["y"] + b["h"] / 2)) < 10 \
                        and 0 < b["x"] - img["x"] < 50:
                    draw.rectangle([SCALE * img["x"], SCALE * img["y"],
                                    SCALE * (img["x"] + img["w"]), SCALE * (img["y"] + img["h"])], fill=MASK_COLOUR)

    # The numbered marks, each after the text it belongs to.
    font = ImageFont.truetype(FONT, SCALE * 18)
    radius = SCALE * 14
    for number, text, tag, distance in MARKS:
        b = find(boxes, text, tag)
        cx = SCALE * (b["textRight"] + distance)
        cy = SCALE * (b["y"] + b["h"] / 2)
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=MARK_COLOUR)
        draw.text((cx, cy), str(number), font=font, fill="white", anchor="mm")

    figure = page.crop((0, round(SCALE * top), SCALE * WIDTH, round(SCALE * bottom)))
    figure.save(args.out, optimize=True)
    print(f"{args.out}: {figure.width}x{figure.height} pixels, {masked} places covered")


if __name__ == "__main__":
    main()
