# Changelog

## 1.1.2 (24 December 2026)

No name, id, spelling or point changed.

- The licence note, the summary for assistants and the Zenodo record say what the tables hold: names, ids, label points
  and population estimates, not names and ids only.
- Checks of the tables, the links and the release number on every push.

## 1.1.1 (17 December 2026)

- First release archived on Zenodo, with a DOI. No change in the data.
- New `NOTICE` file with the credit line.
- README: short FAQ, BibTeX, links to the editions on other platforms and to the rest of Taza's open data. No data
  changed.

## 1.1.0 (14 December 2026)

- New table `data/area-points.csv`: one label point inside each of 224 areas, from Dubai Municipality's community
  shapes, with the Dubai Statistics Center population estimates for 2018, 2022 and 2025 for 159 of them. No boundaries.
- 12 names of Palm Jumeirah, Palm Jebel Ali and The World Islands from the PCGN toponymic factfile for the UAE in
  `variants.csv` (register `pcgn_factfile`, no record count): 6,446 rows, 1,352 distinct spellings.
- `match_key` now also folds Latin accents and macrons (ī → i). No key of an earlier row changes.
- README: cover picture, "How to credit", a section for AI assistants and `llms.txt`.

## 1.0.0 (13 December 2026)

First edition.

- 301 areas of the DLD area list, 192 master communities, 208 area–community links, 6,434 spelling rows (1,343 distinct spellings).
- Sources: DLD files as published on 1 December 2026 (transactions, rent contracts, units, buildings, land registry,
  projects, valuations), the DLD area list of 2 October 2026, the service-charge register of 22 September 2026, and
  Dubai Municipality's building register (26 October 2026) and community boundaries (20 October 2026).
  File names in `METHOD.md`.
