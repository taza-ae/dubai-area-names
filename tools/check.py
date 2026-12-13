#!/usr/bin/env python3
"""Checks run before every release. Usage: python3 tools/check.py [data_dir]"""
import csv
import os
import re
import sys
import unicodedata

DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data")
ARABIC = re.compile(r"[\u0600-\u06FF]")
FORBIDDEN = re.compile(r"price|rent_|amount|worth|yield|value|score|verdict|building_name|project_name", re.I)
errors = []


def load(name, header):
    path = os.path.join(DATA, name)
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        errors.append(f"{name}: not UTF-8 ({e})")
        return []
    if text.startswith("\ufeff"):
        errors.append(f"{name}: has a byte-order mark")
    rows = list(csv.reader(text.splitlines()))
    if rows[0] != header:
        errors.append(f"{name}: header {rows[0]} != {header}")
    for c in rows[0]:
        if FORBIDDEN.search(c):
            errors.append(f"{name}: column {c} looks like a value column, not a name")
    for i, r in enumerate(rows[1:], 2):
        if len(r) != len(header):
            errors.append(f"{name}:{i}: {len(r)} fields")
        for v in r:
            if v != v.strip():
                errors.append(f"{name}:{i}: leading/trailing space in {v!r}")
            if any(unicodedata.category(ch) in ("Cf", "Cc") for ch in v):
                errors.append(f"{name}:{i}: control or format character in {v!r}")
    return [dict(zip(header, r)) for r in rows[1:]]


def unique(name, rows, col):
    seen = set()
    for r in rows:
        if r[col] in seen:
            errors.append(f"{name}: duplicate {col} {r[col]}")
        seen.add(r[col])
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", r[col]):
            errors.append(f"{name}: bad slug {r[col]!r}")
    return seen


areas = load("areas.csv", ["slug", "name_en", "name_ar", "dld_area_id", "dm_community_no", "master_community_slug",
                           "master_community_en", "master_community_ar", "seen_in"])
comms = load("master-communities.csv", ["slug", "name_en", "name_ar", "dld_master_project_id",
                                        "oa_master_community_id", "seen_in"])
links = load("area-communities.csv", ["area_slug", "community_slug", "records", "share_of_area_records",
                                      "share_of_community_records"])
variants = load("variants.csv", ["variant", "lang", "match_key", "kind", "slug", "register", "field", "records"])
points = load("area-points.csv", ["slug", "dm_community_no", "lat", "lon", "population_2018", "population_2022",
                                  "population_2025"])

a_slugs = unique("areas.csv", areas, "slug")
c_slugs = unique("master-communities.csv", comms, "slug")
unique("areas.csv (dld_area_id)", [{"x": f"id{r['dld_area_id']}"} for r in areas], "x")

for name, rows in (("areas.csv", areas), ("master-communities.csv", comms)):
    for r in rows:
        if r["name_ar"] and not ARABIC.search(r["name_ar"]) or re.search(r"[A-Za-z]", r["name_ar"]):
            errors.append(f"{name}: name_ar of {r['slug']} is not Arabic: {r['name_ar']!r}")
        if not re.search(r"[A-Za-z]", r["name_en"]) or ARABIC.search(r["name_en"]):
            errors.append(f"{name}: name_en of {r['slug']} is not Latin: {r['name_en']!r}")
for r in areas:
    if r["master_community_slug"] and r["master_community_slug"] not in c_slugs:
        errors.append(f"areas.csv: {r['slug']} -> unknown community {r['master_community_slug']}")
for r in comms:
    if not r["name_ar"]:
        print(f"note: no Arabic name in the registers for community {r['slug']}")
for r in links:
    if r["area_slug"] not in a_slugs or r["community_slug"] not in c_slugs:
        errors.append(f"area-communities.csv: unknown slug in {r}")
    if not (0 <= float(r["share_of_area_records"] or 0) <= 1 and 0 < float(r["share_of_community_records"]) <= 1):
        errors.append(f"area-communities.csv: share out of range in {r}")
for r in variants:
    pool = a_slugs if r["kind"] == "area" else c_slugs if r["kind"] == "master_community" else None
    if pool is None or r["slug"] not in pool:
        errors.append(f"variants.csv: {r['variant']!r} -> unknown {r['kind']} {r['slug']}")
    if r["register"] == "pcgn_factfile":
        if r["records"] or r["kind"] != "area":
            errors.append(f"variants.csv: a PCGN row has records or is not an area: {r}")
    elif not r["records"].isdigit() or int(r["records"]) < 1:
        errors.append(f"variants.csv: bad records in {r}")
    has_ar, has_en = bool(ARABIC.search(r["variant"])), bool(re.search(r"[A-Za-z]", r["variant"]))
    want = "ar" if has_ar and not has_en else "en" if has_en and not has_ar else "mixed"
    if r["lang"] != want:
        errors.append(f"variants.csv: lang {r['lang']} for {r['variant']!r}")
dm_of = {r["slug"]: r["dm_community_no"] for r in areas}
unique("area-points.csv", points, "slug")
for r in points:
    if r["slug"] not in a_slugs or dm_of.get(r["slug"]) != r["dm_community_no"]:
        errors.append(f"area-points.csv: {r['slug']} unknown or its community number differs from areas.csv")
    if not (24.5 < float(r["lat"]) < 25.5 and 54.8 < float(r["lon"]) < 56.4):
        errors.append(f"area-points.csv: point of {r['slug']} is outside Dubai")
    pop = [r[c] for c in ("population_2018", "population_2022", "population_2025")]
    if any(pop) and not all(x.isdigit() for x in pop):
        errors.append(f"area-points.csv: bad population in {r}")
# every official name is itself a variant of its slug
vset = {(r["variant"], r["kind"], r["slug"]) for r in variants}
for r in areas:
    for n in (r["name_en"], r["name_ar"]):
        if (n, "area", r["slug"]) not in vset:
            errors.append(f"variants.csv: official name {n!r} of {r['slug']} missing")
for r in comms:
    for n in (r["name_en"], r["name_ar"]):
        if n and (n, "master_community", r["slug"]) not in vset:
            errors.append(f"variants.csv: official name {n!r} of {r['slug']} missing")

print(f"areas {len(areas)}, master communities {len(comms)}, links {len(links)}, variant rows {len(variants)}, "
      f"distinct spellings {len({r['variant'] for r in variants})}, label points {len(points)} "
      f"({sum(1 for r in points if r['population_2025'])} with population)")
if errors:
    print("\n".join(errors[:50]))
    print(f"{len(errors)} problem(s)")
    sys.exit(1)
print("all checks passed")
