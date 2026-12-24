#!/usr/bin/env python3
"""Draw how many official English spellings each area of Dubai has, from data/variants.csv.

    python3 tools/build_chart.py           # writes img/spellings.svg and img/spellings-dark.svg
    python3 tools/build_chart.py --check   # fails if the pictures are not what the tables give

Standard library only.
"""
import collections
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "'Helvetica Neue', Helvetica, Arial, 'Noto Sans', 'Noto Sans Arabic', sans-serif"
THEMES = {
    "": {"surface": "#ffffff", "text": "#12263a", "soft": "#526777", "line": "#d5dee4", "main": "#0b7a99", "rest": "#8097a5"},
    "-dark": {"surface": "#0f1b2d", "text": "#eef4f7", "soft": "#a9bbc7", "line": "#2b3d52", "main": "#3fb0c6", "rest": "#64798a"},
}
WIDTH = 720


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def table(name):
    with open(os.path.join(ROOT, *name.split("/")), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def short(n):
    """1339100 -> 1.34M, 69180 -> 69K, 190 -> 190"""
    if n >= 1000000:
        return "%.2fM" % (n / 1000000) if n < 10000000 else "%.1fM" % (n / 1000000)
    return "%.0fK" % (n / 1000) if n >= 10000 else "{:,}".format(n)


def chart():
    names = collections.defaultdict(set)
    for r in table("data/variants.csv"):
        if r["kind"] == "area" and r["lang"] == "en":
            names[r["slug"]].add(r["variant"].casefold())      # AL BADA and Al Bada are one spelling
    count = collections.Counter(len(v) for v in names.values())
    several = sum(n for k, n in count.items() if k > 1)
    title = ["%d of Dubai's %d official areas" % (several, len(names)), "have more than one English spelling"]
    subtitle = ["Spellings in the open registers, capitals ignored.", "AL BADA, AL BADA' and AL BADA`A are one place."]
    rows = [("%d spelling%s" % (k, "" if k == 1 else "s"), count[k], k > 1) for k in sorted(count)]
    return title, subtitle, rows, "Taza from DLD and Dubai Municipality open data"




def draw(theme):
    c = THEMES[theme]
    title, subtitle, rows, source = chart()
    left, top, step, thick = 170, 44 + 38 * len(title) + 30 * len(subtitle) + 14, 46, 22
    height = top + step * len(rows) + 58
    most, room = max(n for _, n, _ in rows), WIDTH - left - 28 - 96
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">'
           % (WIDTH, height, WIDTH, height, esc(" ".join(title)).replace('"', "&quot;")),
           '<rect width="%d" height="%d" rx="12" fill="%s"/>' % (WIDTH, height, c["surface"]),
           '<g font-family="%s">' % FONT]
    y = 20
    for line in title:
        y += 38
        out.append('<text x="28" y="%d" font-size="30" font-weight="700" fill="%s">%s</text>' % (y, c["text"], esc(line)))
    for line in subtitle:
        y += 30
        out.append('<text x="28" y="%d" font-size="21" fill="%s">%s</text>' % (y, c["soft"], esc(line)))
    for i, (label, n, main) in enumerate(rows):
        y = top + step * i
        w = max(3.0, room * n / most)
        r = min(4.0, w / 2)
        out.append('<text x="%d" y="%d" font-size="22" text-anchor="end" fill="%s">%s</text>' % (left - 14, y + 19, c["text"], esc(label)))
        out.append('<path d="M%d %dh%.1fa%.1f %.1f 0 0 1 %.1f %.1fv%.1fa%.1f %.1f 0 0 1 -%.1f %.1fh-%.1fz" fill="%s"/>'
                   % (left, y, w - r, r, r, r, r, thick - 2 * r, r, r, r, r, w - r, c["main" if main else "rest"]))
        out.append('<text x="%.1f" y="%d" font-size="22" font-weight="600" fill="%s">%s</text>' % (left + w + 10, y + 19, c["text"], short(n)))
    out.append('<path d="M%d %dv%d" stroke="%s"/>' % (left, top - 8, step * len(rows) - 8, c["line"]))
    out.append('<text x="28" y="%d" font-size="17" fill="%s">%s</text>' % (height - 22, c["soft"], esc(source)))
    out.append('<text x="%d" y="%d" font-size="17" font-weight="700" text-anchor="end" fill="%s">taza.ae</text>' % (WIDTH - 28, height - 22, c["text"]))
    return "\n".join(out + ["</g>", "</svg>"]) + "\n"



def main():
    stale = []
    for theme in THEMES:
        name = "img/spellings%s.svg" % theme
        path, svg = os.path.join(ROOT, name), draw(theme)
        if "--check" in sys.argv:
            with open(path, encoding="utf-8") as f:
                if f.read() != svg:
                    stale.append(name)
        else:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(svg)
    if stale:
        sys.exit("out of date, run python3 tools/build_chart.py: " + ", ".join(stale))
    print("img/spellings: " + ("up to date" if "--check" in sys.argv else "written"))


if __name__ == "__main__":
    main()
