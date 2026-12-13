#!/usr/bin/env python3
"""Build data/area-points.csv: one label point (lat/lon) inside each area, plus Dubai Statistics Center population.

Inputs (open data from Dubai Pulse / data.dubai):
  1. the Dubai Municipality community layer (KML, one polygon per community, field COMM_NUM)
  2. the DSC table "Estimated Population by Community" (data.dubai dataset 2123655) as a CSV
     with the columns code,2018,2022,2025 (code = Dubai Municipality community number)

The join is area level only: data/areas.csv carries each area's Dubai Municipality community number
(dm_community_no). Each number belongs to exactly one area and each area has at most one number, so the
crosswalk is one to one; the script stops if that ever changes.

The point is the pole of inaccessibility of the community polygon (shapely.ops.polylabel): the point inside
the shape that is farthest from its edge, which is where a map label sits best. It always falls inside the
polygon, unlike a centroid. No polygon is written out.

Usage: python tools/build_points.py community.kml[.gz] population_by_community.csv
Needs: shapely (pip install shapely).
"""
import csv, gzip, os, re, sys
from shapely.geometry import Polygon
from shapely.ops import polylabel

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(DATA, "area-points.csv")
HEADER = ["slug", "dm_community_no", "lat", "lon", "population_2018", "population_2022", "population_2025"]


def read_kml(path):
    raw = gzip.open(path, "rt", encoding="utf-8").read() if path.endswith(".gz") else open(path, encoding="utf-8").read()
    shapes = {}
    for pm in raw.split("<Placemark")[1:]:
        no = re.search(r'name="COMM_NUM">\s*(\d+)\s*<', pm).group(1)
        rings = re.findall(r"<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>", pm, re.S)
        holes = re.findall(r"<innerBoundaryIs>.*?<coordinates>(.*?)</coordinates>", pm, re.S)
        pts = lambda s: [tuple(map(float, c.split(",")[:2])) for c in s.split()]
        if len(rings) != 1:
            sys.exit(f"community {no}: expected one outer ring, found {len(rings)}")
        if no in shapes:
            sys.exit(f"community {no} appears twice in the KML")
        shapes[no] = Polygon(pts(rings[0]), [pts(h) for h in holes]).buffer(0)
    return shapes


def read_population(path):
    rows = [r for r in csv.reader(open(path, encoding="utf-8")) if r and not r[0].startswith("#")]
    head, body = rows[0], rows[1:]
    if head != ["code", "2018", "2022", "2025"]:
        sys.exit(f"unexpected population header {head}")
    return {r[0]: r[1:] for r in body}


def main(kml, pop_csv):
    shapes, pop = read_kml(kml), read_population(pop_csv)
    areas = list(csv.DictReader(open(os.path.join(DATA, "areas.csv"), encoding="utf-8")))
    nos = [a["dm_community_no"] for a in areas if a["dm_community_no"]]
    if len(nos) != len(set(nos)) or any(";" in n for n in nos):
        sys.exit("the area to community crosswalk is no longer one to one")
    out, no_shape = [], []
    for a in areas:
        no = a["dm_community_no"]
        if not no:
            continue
        if no not in shapes:
            no_shape.append(no)
            continue
        g = shapes[no]
        part = max(g.geoms, key=lambda p: p.area) if g.geom_type == "MultiPolygon" else g
        p = polylabel(part, tolerance=1e-6)
        assert g.contains(p), no
        out.append([a["slug"], no, f"{p.y:.5f}", f"{p.x:.5f}"] + pop.get(no, ["", "", ""]))
    out.sort(key=lambda r: r[0])
    text = ",".join(HEADER) + "\n" + "".join(",".join(r) + "\n" for r in out)
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != text:
        open(OUT, "w", encoding="utf-8", newline="").write(text)
    used = {r[1] for r in out}
    print(f"points {len(out)}, with population {sum(1 for r in out if r[4])}")
    print(f"areas whose community number is not in the KML: {no_shape or 'none'}")
    print(f"population communities with no area: {sorted(set(pop) - used) or 'none'}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
