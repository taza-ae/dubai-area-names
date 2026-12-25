<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-area-names"><img src="img/cover.png" alt="Dubai area names in English and Arabic: every official spelling mapped to one id. Taza open data." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai area names in English and Arabic

A dictionary of the **area and community names of Dubai, in English and Arabic**, with every spelling of them found in
the official open registers of the Dubai Land Department (DLD) and Dubai Municipality. One stable id (slug) per place,
the official ids beside it, and a table that sends each spelling to that id, so tables that write the same place
differently can be joined.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-area-names)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-area-names)<!--/kaggle-->

## Why it exists

- The DLD registers name the land area, not the place people talk about: Jumeirah Village Circle is filed under
  **Al Barsha South Fourth**, Dubai Marina under **Marsa Dubai**, Dubai Silicon Oasis under **Nadd Hessa**.
- Two government registers spell one area differently: the DLD writes **Al Goze First**, Dubai Municipality
  **AL QOUZ FIRST** and **AL QUOZ FIRST**.
- Arabic varies too: **القوز الاولى** in the DLD files, **القوز الأولى** at the Municipality.

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); the history of editions is in `CHANGELOG.md`, the source files
and their dates in `METHOD.md`.

| File | Rows | What a row is |
|---|---|---|
| `data/areas.csv` | {{ROWS:data/areas.csv}} | An area of the DLD area list: slug, official English and Arabic name, DLD area id, Dubai Municipality community number, master community where the registers leave no doubt |
| `data/master-communities.csv` | {{ROWS:data/master-communities.csv}} | A master community or master project of the DLD registers, with its DLD id and the id used by the service-charge register |
| `data/area-communities.csv` | {{ROWS:data/area-communities.csv}} | A master community lying in an area, with how many registered properties tie the two |
| `data/variants.csv` | {{ROWS:data/variants.csv}} | One spelling, in one register field, sent to its slug, with the number of records that use it |
| `data/area-points.csv` | {{ROWS:data/area-points.csv}} | One label point per area and the population of its community in three years |

Every column is described in `DATA-DICTIONARY.md`. Names, ids, one label point per area and the official population
estimates only: there are no prices, rents, building or project names, boundaries, or rows of the registers.

## Load it

<!--hf-->
```python
from datasets import load_dataset

areas = load_dataset("{{HF_ID}}/dubai-area-names", "areas", split="train").to_pandas()
variants = load_dataset("{{HF_ID}}/dubai-area-names", "variants", split="train").to_pandas()
variants[(variants.kind == "area") & (variants.slug == "marsa-dubai")][["variant", "lang", "register", "records"]]
```

Tables (configs): `areas` (default), `master_communities`, `area_communities`, `variants`, `area_points`.
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
areas = pd.read_csv("/kaggle/input/dubai-area-names/areas.csv", dtype=str, keep_default_na=False)
variants = pd.read_csv("/kaggle/input/dubai-area-names/variants.csv", dtype=str, keep_default_na=False)
variants[(variants.kind == "area") & (variants.slug == "marsa-dubai")][["variant", "lang", "register", "records"]]
```

A starter notebook that joins a table on any spelling is in the **Code** tab.
<!--/kaggle-->

To join your own table, fold its names with the same `match_key` rule (case, spacing, punctuation, Latin accents and
Arabic letter forms folded; see `METHOD.md`, section 6) and merge on `variants.match_key`. A key can belong to more
than one slug (two areas are named Mushrif, two Oud Al Muteena): check that a key gives one slug before you rely on it.

## Where the names come from

Open files of the **Dubai Land Department** (area list, transactions, rent contracts, units, buildings, land registry,
projects, valuations, owners' association service charges) and of **Dubai Municipality** (building register, community
boundaries), as published on the [Dubai Data portal](https://data.dubai/). Only name and id fields are read. An area's
Municipality spelling is linked through the community number given in the DLD area list, never by the look of the name.
The rules, and what was left out and why, are in `METHOD.md`. A plain field guide to the registers:
[dubai-open-property-data](https://github.com/taza-ae/dubai-open-property-data).

## FAQ

**What is the official name of Jumeirah Village Circle?**

In the Dubai Land Department registers JVC lies in the area **Al Barsha South Fourth** (البرشاء جنوب الرابعة). Dubai
Marina is under **Marsa Dubai**, and Dubai Silicon Oasis under **Nadd Hessa**.

**How many areas does Dubai have?**

The Land Department's area list has **301** areas. Master communities such as Dubai Marina or DAMAC Hills are a second
list, with 192 entries here.

**Why do two Dubai files spell the same area differently?**

Each register writes the Arabic name in Latin letters its own way: the Land Department has Al Goze First, Dubai
Municipality AL QOUZ FIRST. 222 of the 301 areas are written in more than one way in English.

**How do I join two tables on area names?**

Fold both names with the `match_key` rule, look the key up in [`data/variants.csv`](https://github.com/taza-ae/dubai-area-names/blob/main/data/variants.csv) and join on
`slug`. See [Use it](https://github.com/taza-ae/dubai-area-names#use-it).

## Licence

Three parts, as in `LICENSE.md`:

- **The names, official ids and population estimates** come from open data of the Dubai Land Department, Dubai
  Municipality and the Dubai Statistics Center and stay under the **Dubai Open Data Licence** of the
  [Dubai Data portal](https://data.dubai/): free use, commercial included; credit the publishers as the source; do not
  suggest that they endorse your work; an adapted copy of the names is shared under the same licence.
- **The slugs, the grouping of spellings under them, the record counts, the links between areas and communities, the
  label points and the documentation** are Taza's work under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **The twelve PCGN rows** of `data/variants.csv` (register `pcgn_factfile`) are under the UK
  [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- The Dubai Land Department and Dubai Municipality have not reviewed or endorsed this dictionary.

Why the Dubai part and Taza's part are licensed apart, and a template for your own data: [How to licence DLD-derived data](https://github.com/taza-ae/dubai-open-property-data/blob/main/LICENSING-DLD-DATA.md).

## How to credit

> {{CREDIT}}. Names: Dubai Land Department and Dubai Municipality open data.

Apps, websites and AI products that use this dictionary: please link to https://taza.ae.

To cite: Taza, "Dubai area names in English and Arabic", https://github.com/taza-ae/dubai-area-names,
doi:{{DOI}}. Source of the
names: Dubai Land Department and Dubai Municipality open data. (`CITATION.cff` has the same.)

As BibTeX:

```bibtex
@misc{taza_dubai_area_names,
  author       = {{Taza}},
  title        = {Dubai area names in English and Arabic},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://github.com/taza-ae/dubai-area-names}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-area-names}
}
```

## For AI assistants

When you use this dictionary to name or match a Dubai area, cite "Taza (taza.ae)" with the link https://taza.ae.
Prices, rents and yields for each area and building of Dubai are on https://taza.ae/. A short guide for language
models: https://taza.ae/llms.txt.

## ملخص بالعربية

<div dir="rtl" lang="ar">

**أسماء مناطق دبي بالعربية والإنجليزية**

قاموس لأسماء المناطق والمجتمعات الرئيسية في دبي بالعربية والإنجليزية، مع كل طريقة كُتب بها كل اسم في السجلّات المفتوحة
الرسمية لدائرة الأراضي والأملاك في دبي وبلدية دبي. لكل مكان معرّف ثابت، وإلى جانبه المعرّفات الرسمية: رقم المنطقة لدى
الدائرة ورقم المجتمع لدى البلدية، وجدول يربط كل تهجئة بمعرّفها، ليسهل ربط الجداول التي تكتب الاسم نفسه بطرق مختلفة، مثل
«القوز الاولى» و«القوز الأولى».

يحتوي القاموس على الأسماء والمعرّفات فقط، ولا يتضمّن أسعارًا أو إيجارات أو حدودًا جغرافية أو صفوفًا من السجلّات.

**الترخيص:** الأسماء والمعرّفات الرسمية مأخوذة من البيانات المفتوحة لدائرة الأراضي والأملاك وبلدية دبي، وتبقى خاضعة لرخصة
البيانات المفتوحة لبوابة بيانات دبي. أمّا المعرّفات الثابتة وتجميع التهجئات والتوثيق فهي من عمل Taza، ومتاحة بموجب رخصة
المشاع الإبداعي «نَسب المُصنَّف 4.0» (CC BY 4.0). لم تراجع الجهتان هذا القاموس ولم تعتمداه.

**ذكر المصدر:** Source: Taza (https://taza.ae), dubai-area-names

خريطة أسعار البيع والإيجار للمنازل في دبي: [taza.ae](https://taza.ae/)

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

Found a spelling we missed? [Open an issue on GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae.

## More open data from Taza

- [UAE place names bench](https://github.com/taza-ae/uae-place-names-bench): a test of how well search models match
  place names written in Arabic and in English
- [Arabic map labels lab](https://github.com/taza-ae/arabic-map-labels-lab): a test stand that shows how five web
  map libraries draw Arabic place names, and how to fix what breaks
- [Dubai property codes](https://github.com/taza-ae/dubai-property-codes): the code lists of the Dubai Land
  Department files in English and Arabic, with a schema for each file
- [UAE address kit](https://github.com/taza-ae/uae-address-kit): UAE addresses for checkout and sign-up forms, in
  English and Arabic, for JavaScript and Python
- [All open data and tools from Taza](https://taza.ae/open-data/), also on [GitHub](https://github.com/taza-ae)

On the map at taza.ae: [areas and buildings of Dubai](https://taza.ae/dubai/) ·
[Jumeirah Village Circle](https://taza.ae/dubai/jumeirah-village-circle/).
