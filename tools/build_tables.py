#!/usr/bin/env python3
"""Build the dictionary tables from the counts written by extract_names.py.

Usage: python3 build_tables.py <names.json> <out_data_dir>

Writes:
  areas.csv              one row per area of the DLD area lookup
  master-communities.csv one row per master community / master project
  area-communities.csv   which master communities lie in which area, by register rows
  variants.csv           every spelling seen -> slug, with register and record count
"""
import collections
import csv
import json
import os
import re
import sys
import unicodedata

SRC, OUT = sys.argv[1], sys.argv[2]
d = json.load(open(SRC, encoding="utf-8"))


def _strip_format(x):
    # invisible bidi/format characters (e.g. U+202E) found in a few Arabic names are dropped
    return "".join(ch for ch in x if unicodedata.category(ch) != "Cf").strip() if isinstance(x, str) else x


for _k in ("area", "master", "dm"):
    d[_k] = [[_strip_format(x) for x in row] for row in d[_k]]
d["lkp_areas"] = [{k: _strip_format(v) for k, v in r.items()} for r in d["lkp_areas"]]

ID_REGISTERS = ("units", "buildings", "land_registry")  # rows that carry both area_id and master_project_id
REGISTER_ORDER = ["lkp_areas", "transactions", "rent_contracts", "units", "buildings", "land_registry",
                  "projects", "valuation", "service_charges", "dm_buildings", "dm_communities", "pcgn_factfile"]

ARABIC = re.compile(r"[\u0600-\u06FF]")
LATIN = re.compile(r"[A-Za-z]")


def lang(s):
    a, l = bool(ARABIC.search(s)), bool(LATIN.search(s))
    return "ar" if a and not l else "en" if l and not a else "mixed" if a and l else "other"


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def match_key(s):
    """Loose key for joining: case, spacing, punctuation, Latin accents and Arabic letter forms folded."""
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub("[\u00C0-\u024F\u1E00-\u1EFF]", lambda m: unicodedata.normalize("NFKD", m.group())[0], s)  # ī -> i
    s = re.sub(r"[\u064B-\u0652\u0640]", "", s)              # harakat, tatweel
    s = re.sub("[\u0622\u0623\u0625\u0671]", "\u0627", s)    # alef forms -> alef
    s = s.replace("\u0629", "\u0647").replace("\u0649", "\u064A")  # teh marbuta -> heh, alef maksura -> yeh
    return re.sub(r"[^0-9a-z\u0621-\u064A]+", "", s)


def skeleton(s):
    """Consonant skeleton of a Latin name, to tell a respelling from a different name."""
    s = s.lower().replace("ind.", "industrial ")
    s = re.sub(r"[^a-z0-9]", "", s)
    s = re.sub(r"[aeiouy]", "", s)
    return re.sub(r"(.)\1+", r"\1", s)


def same_name(a, b):
    if lang(a) == "ar" or lang(b) == "ar":
        return match_key(a) == match_key(b)
    return skeleton(a) == skeleton(b)


ORD_EN = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
          "ninth": 9, "tenth": 10}
ORD_AR = {"اولى": 1, "اولي": 1, "ثانيه": 2, "ثالثه": 3, "رابعه": 4, "خامسه": 5, "سادسه": 6, "سابعه": 7, "ثامنه": 8,
          "تاسعه": 9, "عاشره": 10}


def ordinals(s):
    out = set()
    for w in re.findall(r"[A-Za-z]+|\d+|[\u0600-\u06FF]+", s):
        k = match_key(w)
        k = k[2:] if k.startswith("ال") else k
        if w.isdigit():
            out.add(int(w))
        elif w.lower() in ORD_EN:
            out.add(ORD_EN[w.lower()])
        elif k in ORD_AR:
            out.add(ORD_AR[k])
    return out


# ---------------- areas ----------------
lkp = {r["area_id"]: r for r in d["lkp_areas"]}
area_regs = collections.defaultdict(collections.Counter)   # area_id -> register -> rows
for reg, aid, en, ar, n in d["area"]:
    if aid:
        area_regs[aid][reg] += n

slug_of_area = {}
used = set()
for aid in sorted(lkp, key=lambda x: int(x)):
    s = slugify(lkp[aid]["name_en"])
    if s in used:
        s = f"{s}-{aid}"
    used.add(s)
    slug_of_area[aid] = s

by_munic = {r["municipality_number"]: r["area_id"] for r in d["lkp_areas"]
            if r["municipality_number"] not in ("", "0")}
assert len(by_munic) == len([r for r in d["lkp_areas"] if r["municipality_number"] not in ("", "0")]), "munic not unique"

# ---------------- master communities ----------------
# id-bearing DLD registers define the master project id <-> name pairs
mid_names = collections.defaultdict(collections.Counter)
for reg, mid, aid, en, ar, n in d["master"]:
    if mid and reg in ID_REGISTERS:
        mid_names[mid][(en, ar)] += n
en_to_mid = {}
for mid, c in mid_names.items():
    for (en, ar) in c:
        assert en_to_mid.setdefault(en, mid) == mid, ("name on two ids", en)

sc_names = collections.defaultdict(collections.Counter)
for reg, mid, aid, en, ar, n in d["master"]:
    if reg == "service_charges" and mid not in ("", "-1"):
        sc_names[mid][(en, ar)] += n

communities = {}  # key -> dict
sc_alias = {}     # service-charge id -> DLD community key, by identical English name
for mid, c in mid_names.items():
    (en, ar), _ = c.most_common(1)[0]
    communities[("dld", mid)] = {"name_en": en, "name_ar": ar, "dld_master_project_id": mid, "oa_master_community_id": ""}
for mid, c in sc_names.items():
    if ("dld", mid) in communities:
        old = communities[("dld", mid)]["oa_master_community_id"]
        communities[("dld", mid)]["oa_master_community_id"] = ";".join(x for x in (mid, old) if x)
        continue
    (en, ar), _ = c.most_common(1)[0]
    same = [k for k, v in communities.items() if k[0] == "dld" and match_key(v["name_en"]) == match_key(en)]
    if len(same) == 1:
        sc_alias[mid] = same[0]
        old = communities[same[0]]["oa_master_community_id"]
        communities[same[0]]["oa_master_community_id"] = ";".join(x for x in (old, mid) if x)
    else:
        communities[("oa", mid)] = {"name_en": en, "name_ar": ar, "dld_master_project_id": "", "oa_master_community_id": mid}

used_c = set()
for key in sorted(communities, key=lambda k: (k[0], int(k[1]))):
    c = communities[key]
    s = slugify(c["name_en"]) or f"community-{key[1]}"
    if s in used_c:
        s = f"{s}-{key[0]}{key[1].lstrip('-')}"
    used_c.add(s)
    c["slug"] = s


def community_slug(reg, mid, en):
    if reg == "service_charges":
        if mid in ("", "-1"):
            return None
        key = ("dld", mid) if ("dld", mid) in communities else sc_alias.get(mid, ("oa", mid))
        return communities[key]["slug"]
    if mid:
        return communities[("dld", mid)]["slug"]
    m = en_to_mid.get(en)
    return communities[("dld", m)]["slug"] if m else None


# area <-> community links from rows carrying both ids
link = collections.Counter()
for reg, mid, aid, en, ar, n in d["master"]:
    if reg in ID_REGISTERS and mid and aid:
        link[(aid, mid)] += n
comm_total = collections.Counter()
area_with_master = collections.Counter()
for (aid, mid), n in link.items():
    comm_total[mid] += n
    area_with_master[aid] += n
area_total = collections.Counter({aid: sum(c[r] for r in ID_REGISTERS) for aid, c in area_regs.items()})

# master community of an area: only where the register rows leave no doubt
main_comm = {}
for aid in lkp:
    cands = [(n, mid) for (a, mid), n in link.items() if a == aid]
    if not cands or not area_total[aid]:
        continue
    n, mid = max(cands)
    if (n / area_with_master[aid] >= 0.9          # the area's rows that name a community name this one
            and n / area_total[aid] >= 0.5        # and they are most of the area's rows
            and n / comm_total[mid] >= 0.9):      # and the community lies (almost) wholly in this area
        main_comm[aid] = communities[("dld", mid)]

os.makedirs(OUT, exist_ok=True)


def write(name, header, rows):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), file=sys.stderr)


def regs_list(counter):
    return ";".join(r for r in REGISTER_ORDER if counter.get(r))


dm_no_of_area = {aid: m for m, aid in by_munic.items()}
rows = []
for aid in sorted(lkp, key=lambda x: slug_of_area[x]):
    r = lkp[aid]
    mc = main_comm.get(aid)
    rows.append([slug_of_area[aid], r["name_en"], r["name_ar"], aid, dm_no_of_area.get(aid, ""),
                 mc["slug"] if mc else "", mc["name_en"] if mc else "", mc["name_ar"] if mc else "",
                 regs_list(area_regs.get(aid, {}))])
write("areas.csv", ["slug", "name_en", "name_ar", "dld_area_id", "dm_community_no",
                    "master_community_slug", "master_community_en", "master_community_ar", "seen_in"], rows)

# community register presence
comm_regs = collections.defaultdict(collections.Counter)
for reg, mid, aid, en, ar, n in d["master"]:
    s = community_slug(reg, mid, en)
    if s:
        comm_regs[s][reg] += n
rows = []
for key, c in sorted(communities.items(), key=lambda kv: kv[1]["slug"]):
    rows.append([c["slug"], c["name_en"], c["name_ar"], c["dld_master_project_id"], c["oa_master_community_id"],
                 regs_list(comm_regs[c["slug"]])])
write("master-communities.csv", ["slug", "name_en", "name_ar", "dld_master_project_id", "oa_master_community_id",
                                 "seen_in"], rows)

rows = []
for (aid, mid), n in sorted(link.items(), key=lambda kv: (slug_of_area[kv[0][0]], -kv[1])):
    rows.append([slug_of_area[aid], communities[("dld", mid)]["slug"], n,
                 round(n / area_total[aid], 6) if area_total[aid] else "", round(n / comm_total[mid], 6)])
write("area-communities.csv", ["area_slug", "community_slug", "records", "share_of_area_records",
                               "share_of_community_records"], rows)

# ---------------- variants ----------------
var = collections.Counter()  # (variant, kind, slug, register, field) -> records
for r in d["lkp_areas"]:
    s = slug_of_area[r["area_id"]]
    var[(r["name_en"], "area", s, "lkp_areas", "name_en")] += 1
    var[(r["name_ar"], "area", s, "lkp_areas", "name_ar")] += 1
for reg, aid, en, ar, n in d["area"]:
    if not aid:
        continue
    s = slug_of_area[aid]
    if en:
        var[(en, "area", s, reg, "area_name_en")] += n
    if ar:
        var[(ar, "area", s, reg, "area_name_ar")] += n
dm_left = collections.Counter()
kml = {no: (en, ar) for reg, no, en, ar, n in d["dm"] if reg == "dm_communities"}
for reg, no, en, ar, n in d["dm"]:
    if no in by_munic:
        # a number under which the Municipality gives another ordinal than the DLD lookup (e.g. 2 against 4)
        # is a conflict, not a respelling; keep it only if it is the DLD master community of that area
        aid = by_munic[no]
        want = ordinals(lkp[aid]["name_en"])
        mc = main_comm.get(aid)
        for x in (en, ar):
            if x and ordinals(x) != want and not (mc and (same_name(x, mc["name_en"]) or same_name(x, mc["name_ar"]))):
                dm_left[(reg, no, x if x == en else "", x if x == ar else "")] += n
                if x == en:
                    en = ""
                else:
                    ar = ""
        if not en and not ar:
            continue
    if reg == "dm_buildings" and no in by_munic:
        # the building register sometimes files a parcel under another community's number:
        # keep only respellings of that number's own name (community map or DLD lookup)
        ref = [x for x in kml.get(no, ()) if x] + [lkp[by_munic[no]]["name_en"], lkp[by_munic[no]]["name_ar"]]
        if en and not any(same_name(en, x) for x in ref):
            dm_left[(reg, no, en, "")] += n
            en = ""
        if ar and not any(same_name(ar, x) for x in ref):
            dm_left[(reg, no, "", ar)] += n
            ar = ""
        if not en and not ar:
            continue
    aid = by_munic.get(no)
    if not aid:
        dm_left[(reg, no, en, ar)] += n
        continue
    s = slug_of_area[aid]
    fe, fa = ("community_name_english", "community_name_arabic") if reg == "dm_buildings" else ("CNAME_E", "CNAME_A")
    if en and not en.isdigit():
        var[(en, "area", s, reg, fe)] += n
    if ar:
        var[(ar, "area", s, reg, fa)] += n
for reg, mid, aid, en, ar, n in d["master"]:
    s = community_slug(reg, mid, en)
    if not s:
        continue
    fe, fa = (("master_community_name_en", "master_community_name_ar") if reg == "service_charges"
              else ("master_project_en", "master_project_ar"))
    if en:
        var[(en, "master_community", s, reg, fe)] += n
    if ar:
        var[(ar, "master_community", s, reg, fa)] += n

# area-level names from the PCGN toponymic factfile for the UAE (tools/pcgn.csv, copied by hand); no record counts
PCGN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pcgn.csv")
known_areas = set(slug_of_area.values())
for r in csv.DictReader(open(PCGN, encoding="utf-8")):
    if r["slug"] not in known_areas:
        sys.exit(f"pcgn.csv: unknown area slug {r['slug']}")
    var[(r["variant"], "area", r["slug"], "pcgn_factfile", r["field"])] = ""

rows = []
for (v, kind, s, reg, field), n in sorted(var.items(), key=lambda kv: (kv[0][1], kv[0][2], lang(kv[0][0]), kv[0][0], REGISTER_ORDER.index(kv[0][3]))):
    rows.append([v, lang(v), match_key(v), kind, s, reg, field, n])
write("variants.csv", ["variant", "lang", "match_key", "kind", "slug", "register", "field", "records"], rows)

json.dump({"dm_left_out": [list(k) + [v] for k, v in dm_left.items()]},
          open(os.path.join(os.path.dirname(SRC), "left_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
