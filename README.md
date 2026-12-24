# Caffeine Half-Life & Sleep Cutoff Open Data (`CC-BY-4.0`)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](LICENSE)

Source-verified open datasets, a zero-dependency Python 3 cutoff calculator CLI, and printable reference visuals modeling **caffeine half-life decay** and **latest bedtime cutoff times** across 31 coffees, matcha servings, Japanese loose-leaf teas, konbini PET bottled teas, and naturally caffeine-free evening tisanes.

Every caffeine figure comes directly from published official food tables and manufacturer labels (**MAFF**, **MEXT Item 16035**, **USDA SR28**, **CSPI**, **Ito En**, **Kirin**, **Coca-Cola Japan**, **Pokka Sapporo**), paired with **EFSA (2015)** adult pharmacokinetic half-life benchmarks (`2 h` fast · `4 h` typical · `8 h` slow) and the **Knutti et al. (1982)** `10.5 h` late-pregnancy reference note.

> **Educational reference only (not medical advice):** First-order exponential decay $C(t) = C_0 \cdot 2^{-t / t_{1/2}}$ assumes immediate absorption. Real-world clearance varies with genetics, liver enzymes, medications, smoking, oral contraceptives, and pregnancy.

---

## Release `v1.0.0` Printable & Visual Downloads

Download ready-to-print reference charts from the [GitHub Release `v1.0.0`](https://github.com/carrabre/caffeine-half-life-and-sleep-data/releases/tag/v1.0.0):

- **`caffeine-half-life-bedtime-chart.png`** — High-resolution `1600×2000` editorial wall chart (RGB PNG) comparing EFSA 2 h / 4 h / 8 h decay curves, bedtime remaining caffeine, and cutoff times for 11:00 PM sleep.
- **`caffeine-half-life-bedtime-chart.pdf`** — 1-page printable **US Letter** (`8.5 × 11 in`, `612×792 pt`) vector reference sheet with full decay curves, cutoff schedule, and evening zero-caffeine swaps.
- **Interactive Web Calculator (Free, No Signup):** [Caffeine Half-Life & Sleep Cutoff Calculator](https://www.prefecturestea.com/caffeine-half-life-calculator) · [Zero-Tracking Embed Widget](https://www.prefecturestea.com/embed/caffeine-half-life)
- **Companion Sleep Cutoff Guide:** [Matcha Before Bed? 64 mg Caffeine & Sleep Cutoff Guide](https://www.prefecturestea.com/learn/matcha-before-bed)
- **Caffeine Across Japanese Teas, Konbini Bottles & Coffee:** [Japanese Tea Caffeine Guide](https://www.prefecturestea.com/japanese-tea-caffeine-guide)
- **2027 Dated Caffeine Planners & Policy Guides:** [Ramadan 2027 Caffeine Taper Planner](https://www.prefecturestea.com/ramadan-caffeine-plan-2027) · [England 2027 Under-16 Energy Drink Ban Guide](https://www.prefecturestea.com/energy-drink-ban-england-2027)
- **Hosted Streamable HTTP MCP Endpoint (no auth):** `https://www.prefecturestea.com/mcp` (`plan_caffeine_cutoff` & `find_drink_caffeine`; overview at [prefecturestea.com/agents](https://www.prefecturestea.com/agents))

---

## Repository Contents

| Path | Rows / Format | Description |
| --- | --- | --- |
| [`data/caffeine-drinks.csv`](data/caffeine-drinks.csv) | 31 drinks (`CSV`) | Verified caffeine per serving across coffee, matcha (1–4 g), loose-leaf Japanese teas, konbini PET bottles, and 0 mg evening tisanes. |
| [`data/caffeine-drinks.json`](data/caffeine-drinks.json) | 31 drinks (`JSON`) | 1:1 structured parity with CSV plus model constants (EFSA half-lives, Knutti 1982, FDA 400 mg reference, peer-reviewed matcha sample range). |
| [`data/efsa-half-life-decay-matrix.csv`](data/efsa-half-life-decay-matrix.csv) | 128 rows (`CSV`) | 32 half-hourly & hourly timepoints (`0–24 h`) × 4 half-life profiles (`2 h`, `4 h`, `8 h`, plus `10.5 h` Knutti 1982 late-pregnancy reference) with `% remaining` and `mg remaining` for 11 benchmark drinks. |
| [`data/bedtime-cutoff-schedule.csv`](data/bedtime-cutoff-schedule.csv) | 124 rows (`CSV`) | 31 drinks × 4 bedtime caffeine ceilings (`15`, `25`, `50`, `100 mg`) with exact cutoff hours before bed and latest clock times for an 11:00 PM bedtime. |
| [`scripts/caffeine_cutoff.py`](scripts/caffeine_cutoff.py) | Python 3 CLI | Zero-dependency CLI to inspect drinks, compute caffeine remaining at bedtime, and calculate custom cutoff times (`--json` supported). |
| [`scripts/validate_data.py`](scripts/validate_data.py) | Python 3 validator | Zero-dependency integrity test checking CSV/JSON parity, zero `NaN`/`null` tokens, exact pharmacokinetic arithmetic, and published reference checkpoints. |

---

## Quick Reference: Benchmark Drinks & 11:00 PM Bedtime Cutoffs

Assuming a **25 mg bedtime caffeine ceiling** (strict sleep hygiene) and **EFSA (2015)** adult half-lives (`t_cutoff = t_1/2 × log2(C0 / 25)`):

| Drink | Serving | Caffeine | Cutoff Gap (Fast `2h` / Typical `4h` / Slow `8h`) | Latest Cup for 11:00 PM Bed (`4h` typical) | Source |
| --- | --- | ---: | --- | --- | --- |
| Cold Brew Coffee (Grande) | 473 ml (16 fl oz) | **205 mg** | 6.1 h / **12.1 h** / 24.3 h | **10:51 AM** | CSPI |
| Drip Coffee (MAFF Ref) | 240 ml (8 fl oz) | **144 mg** | 5.1 h / **10.1 h** / 20.2 h | **12:54 PM** | MAFF |
| Espresso (Double Shot) | 60 ml (2 fl oz) | **127 mg** | 4.7 h / **9.4 h** / 18.8 h | **1:37 PM** | USDA SR28 |
| Oi Ocha Koi-cha (Bold PET) | 600 ml bottle | **120 mg** | 4.5 h / **9.1 h** / 18.1 h | **1:57 PM** | Ito En |
| Gyokuro (Shade-Grown) | 60 ml steep | **96 mg** | 3.9 h / **7.8 h** / 15.5 h | **3:14 PM** | MAFF |
| Matcha (Strong Latte, 3 g) | 3 g powder | **96 mg** | 3.9 h / **7.8 h** / 15.5 h | **3:14 PM** | MEXT 16035 |
| Drip Coffee (USDA SR28) | 237 ml (8 fl oz) | **95 mg** | 3.9 h / **7.7 h** / 15.4 h | **3:18 PM** | USDA SR28 |
| Oi Ocha Green / Hojicha (PET) | 600 ml bottle | **78 mg** | 3.3 h / **6.6 h** / 13.1 h | **4:26 PM** | Ito En |
| Black Tea / Wakocha | 240 ml (8 fl oz) | **72 mg** | 3.1 h / **6.1 h** / 12.2 h | **4:54 PM** | MAFF |
| Matcha (Standard Bowl, 2 g) | 2 g powder | **64 mg** | 2.7 h / **5.4 h** / 10.9 h | **5:35 PM** | MEXT 16035 |
| Sencha / Hojicha (Brewed) | 200 ml cup | **40 mg** | 1.4 h / **2.7 h** / 5.4 h | **8:17 PM** | MAFF |
| Genmaicha (Toasted Rice) | 200 ml cup | **20 mg** | 0 h / **0 h** / 0 h | **Anytime (≤ 25 mg)** | MAFF |
| Mugicha / Sobacha | 250 ml glass | **0 mg** | 0 h / **0 h** / 0 h | **Anytime (0 mg)** | Ito En / MEXT |

### Matcha (2 g = 64 mg) Remaining at Bedtime Across EFSA Half-Lives

| Hours Before Bed | Fast Metabolizer (`2 h`) | Typical Adult (`4 h`) | Slow Metabolizer (`8 h`) | Late Pregnancy Ref (`10.5 h`, Knutti 1982) |
| ---: | ---: | ---: | ---: | ---: |
| **3 h** (e.g., 8:00 PM for 11 PM bed) | 22.6 mg (35.4%) | **38.1 mg (59.5%)** | 49.4 mg (77.1%) | 52.5 mg (82.0%) |
| **5 h** (e.g., 6:00 PM for 11 PM bed) | 11.3 mg (17.7%) | **26.9 mg (42.0%)** | 41.5 mg (64.8%) | 46.0 mg (71.9%) |
| **7 h** (e.g., 4:00 PM for 11 PM bed) | 5.7 mg (8.8%) | **19.0 mg (29.7%)** | 34.9 mg (54.5%) | 40.3 mg (63.0%) |
| **9 h** (e.g., 2:00 PM for 11 PM bed) | 2.8 mg (4.4%) | **13.5 mg (21.0%)** | 29.3 mg (45.8%) | 35.3 mg (55.2%) |

---

## Using the Zero-Dependency Python 3 CLI

Requires Python 3.9+ (standard library only, no `pip install`):

```bash
# List all 31 verified drinks and slugs
python3 scripts/caffeine_cutoff.py --list

# Check cutoff times for a 2 g matcha bowl before an 11:00 PM bedtime (<= 25 mg ceiling)
python3 scripts/caffeine_cutoff.py --drink matcha-2g --bedtime 23:00 --ceiling 25

# Check how much caffeine remains at 11:00 PM after a 3:00 PM USDA drip coffee (95 mg)
python3 scripts/caffeine_cutoff.py --drink drip-coffee-usda --bedtime 23:00 --drink-time 15:00 --ceiling 25

# Include the Knutti et al. (1982) 10.5 h late-pregnancy reference and output JSON
python3 scripts/caffeine_cutoff.py --drink cold-brew-coffee --bedtime 22:30 --ceiling 50 --include-pregnancy-ref --json
```

---

## Validation

Run the included zero-dependency validator from the repository root:

```bash
python3 scripts/validate_data.py
```

The validator checks:
- 1:1 parity across `data/caffeine-drinks.csv` and `data/caffeine-drinks.json`
- Zero empty cells, `NaN`, `undefined`, or `null` tokens
- Exact mathematical recomputation of all 128 decay matrix rows and 124 cutoff schedule rows
- Exact reproduction of all 9 published `matcha-before-bed` checkpoints (`3 h`, `5 h`, `7 h` × `2 h`, `4 h`, `8 h`)
- CLI smoke test and canonical `CC-BY-4.0` license metadata

---

## Scientific & Official Data Citations

1. **European Food Safety Authority (EFSA), 2015** — *EFSA Explains Risk Assessment: Caffeine* ([PDF](https://www.efsa.europa.eu/sites/default/files/corporate_publications/files/efsaexplainscaffeine150527.pdf)) & [EFSA Caffeine Topic Overview](https://www.efsa.europa.eu/en/topics/topic/caffeine). Establishes healthy adult caffeine half-life (~4 h average, 2–8 h range) and notes that a single 100 mg dose close to bedtime may reduce sleep duration and alter sleep patterns.
2. **Drake, C., Roehrs, T., Shambroom, J., & Roth, T. (2013)** — *Caffeine Effects on Sleep Taken 0, 3, or 6 Hours before Going to Bed*, Journal of Clinical Sleep Medicine, 9(11):1195–1200 ([PMC3805807](https://pmc.ncbi.nlm.nih.gov/articles/PMC3805807/)). Demonstrated that 400 mg caffeine taken 6 hours before bedtime still reduced objectively monitored total sleep time by more than 1 hour, even when participants' subjective sleep diaries did not detect a statistically significant drop.
3. **Knutti, R., Rothweiler, H., & Schlatter, C. (1982)** — *The effect of pregnancy on the pharmacokinetics of caffeine*, Archives of Toxicology Supplement, 5:187–192 ([DOI 10.1007/978-3-642-68511-8_33](https://doi.org/10.1007/978-3-642-68511-8_33)). Documented mean caffeine half-life rising from ~3 h in non-pregnant women to ~10.5 h during the final 4 weeks of pregnancy.
4. **Harvard T.H. Chan School of Public Health** — *The Nutrition Source: Caffeine* ([link](https://nutritionsource.hsph.harvard.edu/caffeine/)). Summarizes metabolic modifiers including tobacco smoking (faster breakdown) and oral contraceptives / pregnancy (slower breakdown).
5. **Frontiers in Pharmacology (2021)** — *Systematic Analysis of Caffeine Pharmacokinetics* ([DOI 10.3389/fphar.2021.752826](https://doi.org/10.3389/fphar.2021.752826)). Quantifies liver cirrhosis, smoking, and oral contraceptive effects on caffeine clearance.
6. **U.S. Food & Drug Administration (FDA)** — *Spilling the Beans: How Much Caffeine is Too Much?* ([link](https://www.fda.gov/consumers/consumer-updates/spilling-beans-how-much-caffeine-too-much)). Cites 400 mg/day as a general ceiling for healthy adults not generally associated with negative effects while highlighting wide individual sensitivity.
7. **Japan Ministry of Agriculture, Forestry and Fisheries (MAFF)** — *Caffeine in Foods* ([link](https://www.maff.go.jp/j/syouan/seisaku/risk_analysis/priority/hazard_chem/caffeine.html)). Official brewed reference figures for sencha, gyokuro, hojicha, genmaicha, oolong, black tea, and drip coffee.
8. **Japan MEXT Food Composition Database** — *Matcha Powder, Item 16035* ([link](https://fooddb.mext.go.jp/details/foodInfo.pl?ITEM_NO=16_16035_7&VIEW_POPUP=1)). Lists 3.2 g caffeine per 100 g matcha powder (`32 mg/g`). Peer-reviewed 10-product matcha sample range (`17.74–35.01 mg/g`): [DOI 10.1007/s11130-023-01121-2](https://doi.org/10.1007/s11130-023-01121-2).
9. **USDA National Nutrient Database (SR28, Group 14)** — *Beverages* ([PDF](https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg14.pdf)): Brewed coffee item 14209 (`40 mg/100 g`, ~95 mg per 8 fl oz / 237 g) and espresso item 14210 (`212 mg/100 g`, ~127 mg per 2 fl oz / 60 g double shot).
10. **Center for Science in the Public Interest (CSPI)** — *Caffeine Chart* ([link](https://cspi.org/article/how-much-caffeine-coffee-tea-soda-and-other-foods)): Cold brew coffee benchmark (~205 mg per 16 fl oz grande).
11. **Ito En Caffeine-Free Grain Teas FAQ** — ([link](https://www.itoen.jp/customer/faq/38826/)): Barley tea (*mugicha*) and buckwheat tea (*sobacha*) zero-caffeine reference.

---

## Companion Open-Data Repositories & Live Tools (`CC-BY-4.0` Suite)

This repository is part of the **Prefectures Tea** 9-repo open-data & tools suite (8 `CC-BY-4.0` datasets + `MIT` MCP server):

- **Caffeine Half-Life & Sleep Cutoff Calculator:** [prefecturestea.com/caffeine-half-life-calculator](https://www.prefecturestea.com/caffeine-half-life-calculator) · [Embeddable Widget](https://www.prefecturestea.com/embed/caffeine-half-life)
- **Japanese Tea Caffeine Calculator:** [prefecturestea.com/japanese-tea-caffeine-calculator](https://www.prefecturestea.com/japanese-tea-caffeine-calculator) · [Embeddable Widget](https://www.prefecturestea.com/embed/caffeine-calculator)
- **Daily Caffeine Higher or Lower — Zero-Kanji 5-Round Game:** [prefecturestea.com/daily-caffeine-quiz](https://www.prefecturestea.com/daily-caffeine-quiz)
- **Daily Japan Tea Map Quiz (Guess Today's Mystery Tea Prefecture):** [prefecturestea.com/daily-japan-tea-map-quiz](https://www.prefecturestea.com/daily-japan-tea-map-quiz)
- **Coffee-to-Matcha Switch Planner:** [prefecturestea.com/coffee-to-matcha-switch-planner](https://www.prefecturestea.com/coffee-to-matcha-switch-planner)
- **Matcha Before Bed? 64 mg Caffeine & Sleep Cutoff Guide:** [prefecturestea.com/learn/matcha-before-bed](https://www.prefecturestea.com/learn/matcha-before-bed)
- **All Free Japanese Tea Tools & Zero-Tracking Embeds:** [prefecturestea.com/japanese-tea-tools](https://www.prefecturestea.com/japanese-tea-tools)

| Repository | Format & Deliverables | Interactive Companion |
| :--- | :--- | :--- |
| **[`carrabre/caffeine-half-life-and-sleep-data`](https://github.com/carrabre/caffeine-half-life-and-sleep-data)** *(this repo)* | EFSA 2h/4h/8h caffeine half-life decay matrix, 31-drink bedtime cutoff CSV/JSON, Python 3 CLI & PNG/PDF wall chart (`CC-BY-4.0`, [`v1.0.0`](https://github.com/carrabre/caffeine-half-life-and-sleep-data/releases/tag/v1.0.0)) | [Half-Life Calculator](https://www.prefecturestea.com/caffeine-half-life-calculator) · [Embed Half-Life](https://www.prefecturestea.com/embed/caffeine-half-life) |
| **[`carrabre/japanese-tea-brewing-and-caffeine-data`](https://github.com/carrabre/japanese-tea-brewing-and-caffeine-data)** | Verified brewing, caffeine, cultivar & matcha latte CSV/JSON + printable kitchen cheat-sheet PNG & PDF | [Brew Calculator](https://www.prefecturestea.com/japanese-tea-brew-calculator) · [Caffeine Calculator](https://www.prefecturestea.com/japanese-tea-caffeine-calculator) · [Embed Caffeine](https://www.prefecturestea.com/embed/caffeine-calculator) |
| **[`carrabre/coffee-to-matcha-21-day-taper`](https://github.com/carrabre/coffee-to-matcha-21-day-taper)** | Printable 21-day coffee-to-matcha taper tracker PDF, visual checklist & caffeine CSV | [Switch Planner](https://www.prefecturestea.com/coffee-to-matcha-switch-planner) · [Half-Life Calculator](https://www.prefecturestea.com/caffeine-half-life-calculator) |
| **[`carrabre/japan-tea-regions-geo-data`](https://github.com/carrabre/japan-tea-regions-geo-data)** | 19 verified Japanese tea prefectures as RFC 7946 GeoJSON/CSV/JSON, 14-row Shincha harvest calendar & PNG/PDF atlas (`CC-BY-4.0`, [`v1.0.0`](https://github.com/carrabre/japan-tea-regions-geo-data/releases/tag/v1.0.0)) | [Interactive Tea Map](https://www.prefecturestea.com/japanese-tea-map) · [Daily Map Quiz](https://www.prefecturestea.com/daily-japan-tea-map-quiz) · [Embed Map](https://www.prefecturestea.com/embed/japan-tea-map) |
| **[`carrabre/japanese-tea-production-data`](https://github.com/carrabre/japanese-tea-production-data)** | 100-year MAFF tea production, tencha output, Kyoto price ratios & export CSV/JSON + Colab notebook | [Data Explorer](https://www.prefecturestea.com/data/japanese-tea-production) · [Embed Charts](https://www.prefecturestea.com/embed/tea-production-chart) |
| **[`carrabre/japanese-tea-kanji-anki`](https://github.com/carrabre/japanese-tea-kanji-anki)** | 91-card Japanese tea label kanji Anki deck (`.apkg`) + CSV/TSV/JSON | [Label Quiz](https://www.prefecturestea.com/japanese-tea-label-quiz) · [Label Decoder](https://www.prefecturestea.com/japanese-tea-label-decoder) |
| **[`carrabre/japan-konbini-tea-pocket-guide`](https://github.com/carrabre/japan-konbini-tea-pocket-guide)** | 13 verified PET bottle teas JSON/CSV + `1080×1920` lock-screen PNG & printable pocket PDF | [Bottled Tea Guide](https://www.prefecturestea.com/learn/japanese-bottled-tea-guide) |
| **[`carrabre/japanese-green-tea-cafe-operations-kit`](https://github.com/carrabre/japanese-green-tea-cafe-operations-kit)** | Café & restaurant sencha lb/kg yields, 1–5 gal cold-brew batches, cost-per-cup CSV/JSON & US FDA compliance (`CC-BY-4.0`) | [Wholesale Hub](https://www.prefecturestea.com/wholesale) · [Embed Calculator](https://www.prefecturestea.com/embed/wholesale-calculator) |
| **[`carrabre/prefectures-tea-mcp`](https://github.com/carrabre/prefectures-tea-mcp)** | Free zero-key MCP server, CLI & Agent Skill for caffeine half-life, brewing, kanji & MAFF stats (`MIT`) | [All Tools & Embeds](https://www.prefecturestea.com/japanese-tea-tools) · [`llms.txt`](https://www.prefecturestea.com/llms.txt) |

**Free Printables & Machine-Readable Index on Prefectures Tea:** [Printable Tea Charts](https://www.prefecturestea.com/printable-tea-charts) · [Printable Japan Maps](https://www.prefecturestea.com/printable-japan-map) · [Seamless Japanese Patterns](https://www.prefecturestea.com/japanese-patterns) · [All Interactive Tools](https://www.prefecturestea.com/japanese-tea-tools) · [MAFF Open Data Explorer](https://www.prefecturestea.com/data/japanese-tea-production) · [`llms.txt`](https://www.prefecturestea.com/llms.txt) · [`ai-catalog.json`](https://www.prefecturestea.com/.well-known/ai-catalog.json)

---

## License & Citation

- **License:** Creative Commons Attribution 4.0 International ([`CC-BY-4.0`](LICENSE)).
- **Source Attribution:** Full source list in [`NOTICE`](NOTICE). Japanese government statistics (MAFF / MEXT) are compatible with `CC-BY-4.0` under Japan's [Public Data License 1.0](https://www.digital.go.jp/resources/open_data/public_data_license_v1.0).
- **Citation & Package Metadata:** See [`CITATION.cff`](CITATION.cff), [`datapackage.json`](datapackage.json), and [`.zenodo.json`](.zenodo.json).

```text
Carrabre, Alex (2026). Caffeine Half-Life, Pharmacokinetic Decay & Sleep Cutoff Open Data (v1.0.0).
Prefectures Tea. https://github.com/carrabre/caffeine-half-life-and-sleep-data (CC-BY-4.0).
```
