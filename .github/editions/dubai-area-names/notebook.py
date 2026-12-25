# %% [markdown]
# # Dubai area names: starter notebook
#
# One place in Dubai is written many ways: **Al Goze First**, **AL QOUZ FIRST**, **AL QUOZ FIRST**, **القوز الأولى**.
# This dictionary by [Taza](https://taza.ae/) collects every spelling found in the open registers of the Dubai Land
# Department and Dubai Municipality and sends each one to a stable id (slug), so tables can be joined on names.
#
# [Taza](https://taza.ae/): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
#
# GitHub: [taza-ae/dubai-area-names](https://github.com/taza-ae/dubai-area-names) ·
# Prices and rents by area and building: [taza.ae](https://taza.ae/)

# %%
import glob
import re
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd


def table(name):
    """Find a CSV of the dataset on Kaggle; elsewhere read it from GitHub."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    src = hits[0] if hits else f"https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/{name}"
    return pd.read_csv(src, dtype=str, keep_default_na=False)


areas = table("areas.csv")
communities = table("master-communities.csv")
links = table("area-communities.csv")
variants = table("variants.csv")
# Spellings that come from a list of names, not from register rows, have no count: treat it as 0.
variants["records"] = pd.to_numeric(variants["records"]).fillna(0).astype(int)
print(len(areas), "areas,", len(communities), "master communities,", variants["variant"].nunique(), "distinct spellings")
areas.head()

# %% [markdown]
# ## Every spelling of one area
#
# Dubai Marina is filed in the registers under the area **Marsa Dubai**.

# %%
(variants[(variants.kind == "area") & (variants.slug == "marsa-dubai")]
 .groupby(["variant", "lang"], as_index=False)["records"].sum()
 .sort_values(["lang", "records"], ascending=[False, False]))

# %% [markdown]
# ## Join your own table on any spelling
#
# Fold the names with the same `match_key` rule the dictionary uses, then merge.

# %%
def match_key(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[ً-ْـ]", "", s)              # Arabic diacritics and tatweel
    s = re.sub("[آأإٱ]", "ا", s)    # alef forms
    s = s.replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"[^0-9a-zء-ي]+", "", s)


keys = variants[variants.kind == "area"][["match_key", "slug"]].drop_duplicates()
mine = pd.DataFrame({"community": ["AL QUOZ FIRST", "Al Goze First", "القوز الأولى", "Marsa Dubai", "NADD HESSA"]})
mine["match_key"] = mine["community"].map(match_key)
mine.merge(keys, on="match_key", how="left").merge(areas[["slug", "name_en", "name_ar", "dld_area_id"]], on="slug", how="left")

# %% [markdown]
# A key can belong to more than one slug (two areas are named Mushrif). Check before you rely on a match:

# %%
ambiguous = keys.groupby("match_key")["slug"].nunique()
keys[keys.match_key.isin(ambiguous[ambiguous > 1].index)].sort_values("match_key")

# %% [markdown]
# ## Which areas are written in the most ways

# %%
n = (variants[variants.kind == "area"].groupby(["slug", "lang"])["variant"].nunique().unstack(fill_value=0))
n["total"] = n.sum(axis=1)
n = n.join(areas.set_index("slug")["name_en"]).sort_values(["total", "en"], ascending=False).head(20)
fig, ax = plt.subplots(figsize=(9, 7))
ax.barh(n["name_en"][::-1], n["en"][::-1], color="#0f3b5f", label="English spellings")
ax.barh(n["name_en"][::-1], n.get("ar", 0)[::-1], left=n["en"][::-1], color="#9fd8cf", label="Arabic spellings")
ax.set_xlabel("Distinct spellings in the registers")
ax.set_title("Dubai areas written in the most ways", pad=28)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, "Source: Taza (https://taza.ae), dubai-area-names. Names: DLD and Dubai Municipality open data.", fontsize=8, color="#555")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Master communities inside an area
#
# Jumeirah Village Circle sits in the area Al Barsha South Fourth.

# %%
(links.merge(areas[["slug", "name_en"]], left_on="area_slug", right_on="slug")
      .merge(communities[["slug", "name_en"]], left_on="community_slug", right_on="slug", suffixes=("_area", "_community"))
      .assign(records=lambda d: d.records.astype(int))
      .query("name_en_area == 'Al Barsha South Fourth'")
      [["name_en_area", "name_en_community", "records", "share_of_area_records"]]
      .sort_values("records", ascending=False))

# %% [markdown]
# ## Next steps
#
# - Put prices and rents beside the areas: [dubai-net-rental-yields](https://github.com/taza-ae/dubai-net-rental-yields)
#   gives rental yields by area, with the DLD area name in `dld_area_name`.
# - Look up any area or building of Dubai on [taza.ae](https://taza.ae/).
#
# **Credit:** Source: Taza (https://taza.ae), dubai-area-names. Names: Dubai Land Department and Dubai Municipality open
# data (Dubai Open Data Licence); slugs and groupings CC BY 4.0.
