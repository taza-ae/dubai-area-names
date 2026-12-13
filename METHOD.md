# Method

How the tables in `data/` are made. The scripts are in [`tools/`](tools/): `extract_names.py` reads the downloaded files
and counts names, `build_tables.py` builds the four name tables, `build_points.py` builds the label points and
population, `check.py` runs the checks before a release.

## 1. Sources

Open datasets of the Dubai Land Department (DLD) and Dubai Municipality (DM), downloaded from the
[Dubai Data portal](https://data.dubai/). Only name and id columns are read.

| Register (as named in `variants.csv`) | Dataset | Fields read |
|---|---|---|
| `lkp_areas` | DLD area list (`lkp_areas`) | `area_id`, `name_en`, `name_ar`, `municipality_number` |
| `transactions` | DLD Real Estate Transactions | `area_id`, `area_name_en/ar`, `master_project_en/ar` |
| `rent_contracts` | DLD Rent Contracts (Ejari) | `area_id`, `area_name_en/ar`, `master_project_en/ar` |
| `units` | DLD Units | `area_id`, `area_name_en/ar`, `master_project_id`, `master_project_en/ar` |
| `buildings` | DLD Buildings | `area_id`, `area_name_en/ar`, `master_project_id`, `master_project_en/ar` |
| `land_registry` | DLD Land Registry | `area_id`, `area_name_en/ar`, `master_project_id`, `master_project_en/ar` |
| `projects` | DLD Projects | `area_id`, `area_name_en/ar`, `master_project_en/ar` |
| `valuation` | DLD Valuations | `area_id`, `area_name_en/ar` |
| `service_charges` | DLD Owners Association Service Charges | `master_community_id`, `master_community_name_en/ar` |
| `dm_buildings` | DM Building Summary Information | `community_no`, `community_name_english/arabic` |
| `dm_communities` | DM Community boundaries (KML) | `COMM_NUM`, `CNAME_E`, `CNAME_A`; the polygon only for the label point |
| `pcgn_factfile` | [PCGN toponymic factfile: United Arab Emirates](https://www.gov.uk/government/publications/toponymic-factfiles) (September 2023) | Recommended name, name in native script, conventional name, variant names |
| (population) | Dubai Statistics Center, Estimated Population by Community (Data.Dubai table 2123655) | Community number, estimates for 2018, 2022, 2025 |

### Source files of this edition

| Register | File as published |
|---|---|
| transactions | `transactions_2026-12-01_16-01-22` (2 parts) |
| rent_contracts | `rent_contracts_2026-12-01_12-32-34` (11 parts) |
| units | `units_2026-12-01_16-01-21` (3 parts) |
| buildings | `buildings_2026-12-01_14-57-16` |
| land_registry | `land_registry_2026-12-01_15-07-49` |
| projects | `projects_2026-12-01_15-09-39` |
| valuation | `valuation_2026-12-01_15-58-00` |
| service_charges | `oa_service_charges_2026-09-22_09-54-37` |
| lkp_areas | `lkp_areas_2026-10-02_06-34-03` |
| dm_buildings | `building_summary_information_2026-10-26_15-45-26` |
| dm_communities | `community_2026-10-20_09-28-00.kml` |
| pcgn_factfile | `PCGN_Toponymic_Factfile-UAE.pdf` (September 2023) |
| population | Data.Dubai table 2123655, read on 24 November 2026 |

## 2. Reading the names

- Every value is taken as written, with leading and trailing spaces removed. Case, inner spaces, punctuation and
  spelling mistakes are kept: they are what a join meets.
- A few Arabic names carry an invisible right-to-left override character (U+202E). Such format characters are removed.
- Ids are read as integers (`"459.00"` → `459`).
- `records` is the number of rows of the register that use the spelling in that field. In the service-charge register,
  which has one row per cost line, a row is one property group in one budget year. In `lkp_areas` and `dm_communities`
  a name is counted once.
- Empty names, and Municipality names that are only a number (`"700"`), are skipped.

## 3. Areas

- `data/areas.csv` has one row per area of the DLD area list, 301 areas. 285 of them appear in the other registers;
  `seen_in` lists where.
- Every DLD register uses exactly the spelling of the area list for each `area_id`, in English and in Arabic: no DLD file
  in this edition disagrees with it. The official name is therefore that of the area list.
- The slug is the official English name in lower case, with every run of other characters replaced by a hyphen. Two names
  are used by two areas each (Mushrif, Oud Al Muteena); the second area's slug ends with its DLD id (`mushrif-420`).
- **Municipality names** are linked to an area through the municipality number that the DLD area list gives for it
  (`dm_community_no`), never by the look of the name. 232 areas have such a number; 69 have `0` in the list and get no
  Municipality spellings.
- Two filters keep wrong names out:
  1. **Different ordinal.** Under number 919 the DLD list has Al Yufrah 4 and the Municipality's community map has
     AL YUFRAH 2. A name whose number word or digit differs from the DLD name is treated as a conflict and left out,
     unless it is the area's DLD master community (number 302: DLD "Island 2", Municipality "JUMEIRA BAY", whose DLD
     master community is Jumeira Bay).
  2. **Another place's name.** The Municipality's building register sometimes files a parcel under a number with the name
     of another community (for example "OUD AL MUTEENA FIRST" under the number of Al Mizhar Fourth, or
     "Non registered parcel"). From that register a name is kept only if it is a respelling of the number's own name: the
     same consonants in Latin script (vowels, spaces, punctuation and doubled letters ignored, "IND." read as
     "industrial"), or the same `match_key` in Arabic, against the DLD name or the Municipality's community map.
     About 39,000 of the register's rows, in 66 name–number pairs, are left out this way. Some of them are older names of
     the same place, which this test cannot tell from mistakes.

## 4. Master communities

- `data/master-communities.csv` has one row per master community (`master_project` in the DLD files), 192 in all.
- The DLD id (`dld_master_project_id`) and the name come from the units, buildings and land registry, where every id has
  exactly one English and one Arabic name. The transactions, rent contracts and projects carry the name without the id;
  every such name matches one id exactly.
- The service-charge register has its own `master_community_id`. Where it equals a DLD id it is the same community (the
  names agree, or differ only in wording, as "Burj Khalifa District" for "Burj Khalifa"). Thirteen of its ids are not DLD ids:
  three are attached to the DLD community of exactly the same English name (Emirates Living, Palm Jumeirah,
  Uptown Mirdif), and the rest get their own row with no DLD id (Dubai Land, Dubai South, Jumeirah Village…). Its id `-1`,
  "Unspecified", is skipped.
- The slug follows the most used English name; a clash gets a suffix with the register and id.
- One community, Dubai International Academic City, has no Arabic name in any register; `name_ar` is empty.

## 5. Areas and their master communities

- `data/area-communities.csv` counts the rows of the units, buildings and land registry that carry both an area id and a
  master community id: how many properties tie each pair, and what share of the area's and of the community's rows that is.
- `areas.csv` gives an area its master community only when all three hold:
  1. at least 90% of the area's rows that name a master community name this one;
  2. those rows are at least half of all the area's rows;
  3. at least 90% of the community's rows lie in this area.
  36 areas pass (Al Barsha South Fourth → Jumeirah Village Circle, Nadd Hessa → Silicon Oasis, Burj Khalifa →
  DownTown Dubai…). Marsa Dubai does not: it holds Dubai Marina, Dubai Harbour and JBR. For such areas use
  `area-communities.csv`. Nothing is filled from outside the registers.
- Some pairs rest on a handful of rows and may be mistakes in the registers (for example 30 rows of a Dubai Hills
  sub-community in Al Bada). They are kept with their count, so you can set your own threshold.

## 6. Variants and the match key

- `data/variants.csv` has one row per spelling, register field and slug. The official names are in it too, so every
  spelling of a place, the official one included, can be looked up in one table.
- `lang` is `ar` when the spelling has only Arabic letters, `en` when it has only Latin letters.
- `match_key` folds what usually differs between two spellings of the same name: Unicode compatibility forms, case,
  Latin accents and macrons (ī → i), Arabic diacritics and tatweel, the alef forms (أ إ آ ٱ → ا), teh marbuta to heh (ة → ه), alef maqsura to yeh (ى → ي),
  then drops everything but letters and digits. It does not fold transliteration: "AL QOUZ FIRST" and "Al Goze First"
  keep different keys and are tied only by their slug.
- A `match_key` can belong to more than one slug (the two Mushrif areas; Arabic "قرية الجميرا" used for two
  communities). Check this before joining on the key alone.

## 7. PCGN names

The UK Permanent Committee on Geographical Names (PCGN) publishes a toponymic factfile for the UAE. It names three
Dubai places that are DLD areas: Palm Jumeirah (Nakhlat Jumayrah), Palm Jebel Ali (Nakhlat Jabal ‘Alī) and The World
Islands (Juzur al ‘Alam). Its recommended, Arabic-script, conventional and variant names for them are copied by hand
into `tools/pcgn.csv` and added to `variants.csv` with register `pcgn_factfile`, the factfile's column as `field` and an
empty `records`. No other place in the factfile is a Dubai area.

The factfile also explains much of the spread in the registers: the BGN/PCGN system writes ق as q, while Gulf
pronunciation gives g (Al Qouz, Al Quoz, Al Goze); the article ال is romanized Al and often seen as El; the long vowels
are written with macrons that most registers drop (Jumayrah, Jumeirah, Jumeira). These rules are not applied to
generate new spellings: `variants.csv` holds only spellings that a source actually uses.

## 8. Label points and population

- `tools/build_points.py` reads the Municipality community layer and gives each area one point: the pole of
  inaccessibility of its community polygon (`shapely.ops.polylabel`, tolerance 10⁻⁶ degrees), the point inside the
  polygon farthest from its edge. Coordinates are WGS 84, rounded to five decimals (about a metre). The polygons
  themselves are not published.
- An area gets a point through its `dm_community_no` in the DLD area list. Each such number belongs to one area and each
  area has at most one, so there is no splitting or merging; the script stops if that changes. 232 areas have a
  number; 8 of those numbers (301, 451, 500, 600, 888, 900, 916, 918) have no shape in the community layer of this
  edition, which leaves 224 points.
- Population is taken from the Dubai Statistics Center table by the same community number. The table lists communities
  with 3,000 or more residents in 2025: 159 communities, all of them matched to an area. The figures are copied as
  published (one community shows 0 for 2018).

## 9. Checks before a release

`tools/check.py` must pass: all files are UTF-8 without a byte-order mark and parse as CSV with the expected columns;
no value has leading or trailing spaces or control or format characters; slugs are unique and well formed; every
`name_ar` is Arabic and every `name_en` Latin; every slug in `variants.csv`, `area-communities.csv` and `areas.csv`
exists in its table; every official name is present in `variants.csv`; no column holds prices or other values;
every label point belongs to an area with the same community number and lies within Dubai.

## 10. Known limits

- The dictionary holds the spellings of the official registers only. Names used by listings, maps and people ("JVC",
  "Downtown") are not in it unless a register uses them.
- An area of the DLD list is a land area, not a neighbourhood; many market names are master communities instead, and some
  are neither (a single developer project).
- The Municipality does not keep records for some free zones; their areas have DLD spellings only.
- Old names of a place that differ in more than spelling are left out by the filter in section 3.
