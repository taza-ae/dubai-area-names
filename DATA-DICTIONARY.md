# Data dictionary

All files are UTF-8 CSV with a header row, comma separated, text fields quoted where they contain a comma or a quote.
Empty cell = no value. Ids are integers written without decimals. Rules behind each column are in `METHOD.md`.

Words used below:

- **slug**: this dictionary's stable id of a place: lower case Latin letters, digits and hyphens. Areas and master
  communities have separate slugs; the same slug can name an area and a master community (`business-bay`, `palm-jumeirah`).
- **register**: one of the open datasets read, named as in `METHOD.md` section 1.
- **records**: rows of a register (see `METHOD.md` section 2).

## `data/areas.csv`

| Column | Meaning |
|---|---|
| `slug` | Slug of the area |
| `name_en` | English name in the DLD area list, as written there |
| `name_ar` | Arabic name in the DLD area list, as written there |
| `dld_area_id` | `area_id` of the DLD registers |
| `dm_community_no` | Dubai Municipality community number given for the area in the DLD area list; empty where the list has 0 |
| `master_community_slug` | Slug of the area's master community in `master-communities.csv`, only where the registers leave no doubt; empty otherwise |
| `master_community_en` | Its English name |
| `master_community_ar` | Its Arabic name |
| `seen_in` | Registers in which the area id appears, separated by `;` |

## `data/master-communities.csv`

| Column | Meaning |
|---|---|
| `slug` | Slug of the master community |
| `name_en` | English name, the one most used in the DLD units, buildings and land registry (or in the service-charge register for communities only it has) |
| `name_ar` | Arabic name, chosen the same way; empty for one community with no Arabic name |
| `dld_master_project_id` | `master_project_id` of the DLD registers; empty for communities only the service-charge register has |
| `oa_master_community_id` | `master_community_id` of the service-charge register; several ids are separated by `;` |
| `seen_in` | Registers in which the community appears, separated by `;` |

## `data/area-communities.csv`

| Column | Meaning |
|---|---|
| `area_slug` | Slug in `areas.csv` |
| `community_slug` | Slug in `master-communities.csv` |
| `records` | Rows of the DLD units, buildings and land registry with this area and this master community |
| `share_of_area_records` | `records` ÷ all rows of the area in those three registers |
| `share_of_community_records` | `records` ÷ all rows of the community in those three registers |

## `data/variants.csv`

| Column | Meaning |
|---|---|
| `variant` | The spelling, as written in the register (spaces at the ends removed) |
| `lang` | `en` (Latin letters only) or `ar` (Arabic letters only) |
| `match_key` | Folded form for joining: see `METHOD.md` section 6 |
| `kind` | `area` or `master_community` |
| `slug` | Slug of the place in `areas.csv` or `master-communities.csv`, by `kind` |
| `register` | Register in which the spelling was found; `pcgn_factfile` for names from the PCGN factfile |
| `field` | Column of that register (for the factfile: `recommended_name`, `name_in_native_script`, `conventional_name`, `variant_names`) |
| `records` | Rows of that register using the spelling in that column for that place; empty for the PCGN factfile |

## `data/area-points.csv`

| Column | Meaning |
|---|---|
| `slug` | Slug in `areas.csv` |
| `dm_community_no` | Dubai Municipality community number, as in `areas.csv` |
| `lat` | Latitude of the label point, WGS 84, five decimals |
| `lon` | Longitude of the label point, WGS 84, five decimals |
| `population_2018` | Dubai Statistics Center estimate of the community's population in 2018; empty where the table has no row |
| `population_2022` | The same for 2022 |
| `population_2025` | The same for 2025 |
