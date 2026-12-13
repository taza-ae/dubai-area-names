# Dubai area names in English and Arabic

A dictionary of the area and community names of Dubai, in English and Arabic, with every spelling of them found in the
official open registers: the Dubai Land Department (DLD) and Dubai Municipality. One stable id per place, the official
ids beside it, and a table that sends each spelling to that id.

**[Open the map of Dubai homes](https://taza.ae/)** · [areas.csv](data/areas.csv) · [master-communities.csv](data/master-communities.csv) · [variants.csv](data/variants.csv) · [area-communities.csv](data/area-communities.csv) · [Method](METHOD.md) · [Data dictionary](DATA-DICTIONARY.md) · [How to cite](#how-to-cite)

## Why this exists

The same place is written many ways, and joins between Dubai datasets break on it.

- The DLD registers name the land area, not the place people talk about. Jumeirah Village Circle is filed under the area
  **Al Barsha South Fourth**, Dubai Marina under **Marsa Dubai**, Dubai Silicon Oasis under **Nadd Hessa**.
- Two government registers spell one area differently. The DLD writes **Al Goze First**; Dubai Municipality writes
  **AL QOUZ FIRST** and **AL QUOZ FIRST**. The DLD writes **Al Bada**; the Municipality's building register has
  **AL BADA**, **AL BADA\`** and **AL BADA\`A**.
- Arabic varies as well: **القوز الاولى** in the DLD files, **القوز الأولى** at the Municipality; **الخليج التجاري** for
  Business Bay in the DLD files, **بزنس باي** in the service-charge register.
- Master communities change case and wording between registers: **DAMAC HILLS** and **Damac Hills**,
  **International City Phase 3** and **International City Ph 2 & 3**, **Burj Khalifa** and **Burj Khalifa District**.

Listings, maps and data from other sources add their own spellings on top. This dictionary gives a fixed key for each place
and every official spelling of it, so a table that says "AL QUOZ FIRST" and one that says "Al Goze First" can be joined.

## What is in the tables

| File | Rows | What a row is |
|---|---|---|
| [`data/areas.csv`](data/areas.csv) | 301 | An area of the DLD area list: slug, official English and Arabic name, DLD area id, Dubai Municipality community number, and the master community where the registers leave no doubt (36 areas) |
| [`data/master-communities.csv`](data/master-communities.csv) | 192 | A master community or master project of the DLD registers (Jumeirah Village Circle, Dubai Marina, DAMAC HILLS…), with its DLD id and the id used by the service-charge register |
| [`data/area-communities.csv`](data/area-communities.csv) | 208 | A master community lying in an area, with how many registered properties tie the two |
| [`data/variants.csv`](data/variants.csv) | 6,434 | One spelling, in one register field, sent to its slug, with the number of records that use it (1,343 distinct spellings) |

222 of the 301 areas are written in more than one way in English across the registers, and 99 in Arabic.
The columns are described in [`DATA-DICTIONARY.md`](DATA-DICTIONARY.md); where each name comes from and the rules for
joining them are in [`METHOD.md`](METHOD.md).

## Use it

Look up any spelling, or join your own table on the `match_key` (case, spacing, punctuation and Arabic letter forms
folded):

```python
import re, unicodedata
import pandas as pd

base = "https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/"
areas = pd.read_csv(base + "areas.csv", dtype=str, keep_default_na=False)
variants = pd.read_csv(base + "variants.csv", dtype=str, keep_default_na=False)

def match_key(s):  # the same folding as in tools/build_tables.py
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[\u064B-\u0652\u0640]", "", s)
    s = re.sub("[\u0622\u0623\u0625\u0671]", "\u0627", s)
    s = s.replace("\u0629", "\u0647").replace("\u0649", "\u064A")
    return re.sub(r"[^0-9a-z\u0621-\u064A]+", "", s)

keys = variants[variants.kind == "area"][["match_key", "slug"]].drop_duplicates()
mine = pd.DataFrame({"community": ["AL QUOZ FIRST", "Al Goze First", "القوز الأولى", "Marsa Dubai"]})
mine["match_key"] = mine.community.map(match_key)
mine.merge(keys, on="match_key", how="left").merge(areas[["slug", "name_en", "dld_area_id"]], on="slug")
```

The same in DuckDB, straight from the files:

```sql
-- every spelling of Dubai Marina's area and the registers that use it
SELECT v.variant, v.lang, v.register, v.records
FROM 'https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/variants.csv' AS v
WHERE v.kind = 'area' AND v.slug = 'marsa-dubai'
ORDER BY v.lang, v.records DESC;

-- the master communities inside each area, largest first
SELECT a.name_en AS area, c.name_en AS community, l.records
FROM 'https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/area-communities.csv' AS l
JOIN 'https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/areas.csv' AS a ON a.slug = l.area_slug
JOIN 'https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/master-communities.csv' AS c ON c.slug = l.community_slug
ORDER BY a.name_en, l.records DESC;
```

A `match_key` can belong to more than one slug: the DLD list holds two areas named Mushrif and two named Oud Al Muteena,
and a few Arabic community names are shared. Check that a key gives one slug before you rely on it.

## How it is made

The names are read from the open files of the Dubai Land Department (area list, transactions, rent contracts, units,
buildings, land registry, projects, valuations and the owners' association service charges) and of Dubai Municipality
(building register and community boundaries), as published on the [Dubai Data portal](https://data.dubai/). Only name and
id fields are read. Every spelling is counted as it appears, with leading and trailing spaces and a few invisible
direction marks removed.

An area's Municipality spelling is linked through the Municipality community number given in the DLD area list, never by
the look of the name. Spellings the Municipality's building register files under a number that belongs to another name,
and the one number where the two registers disagree on the name, are left out. The master community of an area is filled
only when the registered properties leave no doubt. All rules are in [`METHOD.md`](METHOD.md); the scripts that build and
check the tables are in [`tools/`](tools/).

## What this is not

Names and ids only. There are no prices, rents, yields, building or project names, and no rows of the registers. It is
not a map: there are no boundaries. For the market figures of an area or a building, see [taza.ae](https://taza.ae/).

## Reuse

Free to reuse with credit; see [`LICENSE.md`](LICENSE.md). The names and ids are the publishers' own and stay under the
Dubai Open Data Licence; the slugs, groupings, counts and documentation are Taza's and are released under CC BY 4.0.

## How to cite

> Taza, "Dubai area names in English and Arabic", https://github.com/taza-ae/dubai-area-names.
> Source of the names: Dubai Land Department and Dubai Municipality open data.

The citation is also in [`CITATION.cff`](CITATION.cff): GitHub's **Cite this repository** button in the sidebar gives it in
APA and BibTeX.

## Notes

- The Dubai Land Department and Dubai Municipality have not reviewed or endorsed this dictionary.
- Editions and corrections are listed in [`CHANGELOG.md`](CHANGELOG.md). The source files of each edition are listed in [`METHOD.md`](METHOD.md).
- Found a spelling we missed, or a wrong link? [Open an issue](https://github.com/taza-ae/dubai-area-names/issues/new) or write to info@taza.ae
- A guide to the registers themselves: [Dubai's open property data: a field guide](https://github.com/taza-ae/dubai-open-property-data).

About Taza: [taza.ae](https://taza.ae/) is a free map of Dubai homes that shows registered prices, rents and yields for
each building, from official records.
