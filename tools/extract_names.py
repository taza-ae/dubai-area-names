#!/usr/bin/env python3
"""Count every area and master-community name spelling in the open Dubai registers.

Reads the gzipped CSV/KML files as downloaded from data.dubai (Dubai Pulse) and writes
one JSON file of counts. Only name and id fields are read; no other column is kept.

Usage: python3 extract_names.py <download_dir_dld> <download_dir_dm> <out.json>
"""
import collections
import csv
import glob
import gzip
import json
import os
import re
import sys

csv.field_size_limit(10**9)

DLD, DM, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

# register key -> (file glob, area id col, area en, area ar, master id col, master en, master ar)
REGISTERS = {
    "transactions":  ("transactions_*.csv.gz",  "area_id", "area_name_en", "area_name_ar", None, "master_project_en", "master_project_ar"),
    "rent_contracts":("rent_contracts_*.csv.gz","area_id", "area_name_en", "area_name_ar", None, "master_project_en", "master_project_ar"),
    "units":         ("units_*.csv.gz",         "area_id", "area_name_en", "area_name_ar", "master_project_id", "master_project_en", "master_project_ar"),
    "buildings":     ("buildings_*.csv.gz",     "area_id", "area_name_en", "area_name_ar", "master_project_id", "master_project_en", "master_project_ar"),
    "land_registry": ("land_registry_*.csv.gz", "area_id", "area_name_en", "area_name_ar", "master_project_id", "master_project_en", "master_project_ar"),
    "projects":      ("projects_*.csv.gz",      "area_id", "area_name_en", "area_name_ar", None, "master_project_en", "master_project_ar"),
    "valuation":     ("valuation_*.csv.gz",     "area_id", "area_name_en", "area_name_ar", None, None, None),
    "service_charges":("oa_service_charges_*.csv.gz", None, None, None, "master_community_id", "master_community_name_en", "master_community_name_ar"),
}


def norm_id(v):
    v = (v or "").strip()
    if not v:
        return ""
    try:
        f = float(v)
        return str(int(f)) if f == int(f) else v
    except ValueError:
        return v


def clean(v):
    return (v or "").strip()


def newest(pattern):
    files = sorted(glob.glob(os.path.join(DLD, pattern)))
    if not files:
        return []
    # files of one export share a stamp; keep the newest stamp only
    stamp = lambda p: re.sub(r"_\d{4}\.csv\.gz$", "", os.path.basename(p))
    last = stamp(files[-1])
    return [f for f in files if stamp(f) == last]


out = {"area": [], "master": [], "files": {}}
area_c = collections.Counter()
master_c = collections.Counter()

for reg, (pat, aid, aen, aar, mid, men, mar) in REGISTERS.items():
    files = newest(pat)
    if not files:
        print("no files for", reg, file=sys.stderr)
        continue
    out["files"][reg] = [os.path.basename(f) for f in files]
    seen = set()
    for f in files:
        with gzip.open(f, "rt", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if reg == "service_charges":
                    # one row per budget line: count each property group once per year
                    k = (row.get("property_group_id"), row.get("budget_year"))
                    if k in seen:
                        continue
                    seen.add(k)
                if aen:
                    area_c[(reg, norm_id(row.get(aid)), clean(row.get(aen)), clean(row.get(aar)))] += 1
                if men:
                    m_en, m_ar = clean(row.get(men)), clean(row.get(mar))
                    if m_en or m_ar:
                        master_c[(reg, norm_id(row.get(mid)) if mid else "",
                                  norm_id(row.get(aid)) if aid else "", m_en, m_ar)] += 1
    print(reg, "done", file=sys.stderr)

# official lookup of areas
lkp = sorted(glob.glob(os.path.join(DLD, "lkp_areas_*.csv.gz")))[-1]
out["files"]["lkp_areas"] = [os.path.basename(lkp)]
with gzip.open(lkp, "rt", encoding="utf-8", newline="") as fh:
    out["lkp_areas"] = [
        {"area_id": norm_id(r["area_id"]), "municipality_number": norm_id(r["municipality_number"]),
         "name_en": clean(r["name_en"]), "name_ar": clean(r["name_ar"])} for r in csv.DictReader(fh)]

# Dubai Municipality: building register (community fields) and community boundaries (KML)
dm_c = collections.Counter()
bs = sorted(glob.glob(os.path.join(DM, "building_summary_information_*.csv.gz")))
out["files"]["dm_buildings"] = [os.path.basename(f) for f in bs]
for f in bs:
    with gzip.open(f, "rt", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            dm_c[("dm_buildings", norm_id(r.get("community_no")), clean(r.get("community_name_english")),
                  clean(r.get("community_name_arabic")))] += 1
kml = sorted(glob.glob(os.path.join(DM, "community_*.kml.gz")))[-1]
out["files"]["dm_communities"] = [os.path.basename(kml)]
txt = gzip.open(kml, "rt", encoding="utf-8").read()
for block in re.findall(r"<SchemaData.*?</SchemaData>", txt, re.S):
    d = dict(re.findall(r'<SimpleData name="(\w+)">(.*?)</SimpleData>', block, re.S))
    dm_c[("dm_communities", norm_id(d.get("COMM_NUM")), clean(d.get("CNAME_E")), clean(d.get("CNAME_A")))] += 1

out["area"] = [list(k) + [v] for k, v in area_c.items()]
out["master"] = [list(k) + [v] for k, v in master_c.items()]
out["dm"] = [list(k) + [v] for k, v in dm_c.items()]
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False)
print("written", OUT, len(out["area"]), len(out["master"]), len(out["dm"]), file=sys.stderr)
