[README (1).md](https://github.com/user-attachments/files/36714759/README.1.md)
# handling-it-alone-mental-health-dashboard
Power BI report on US mental health treatment gaps (NSDUH 2025) and what is known in Nigeria.
# Handling It Alone: Mental Health Care Access in America

An interactive Power BI report on who has a mental illness in the US, who gets treatment, and why many people don't. It uses the 2025 National Survey on Drug Use and Health (NSDUH) and adds a short page on what is, and is not, known about mental health care in Nigeria.

**The finding at the centre:** among US adults who felt they needed mental health care and did not get it, the most common reason was thinking they should be able to handle it on their own (72.9% for adults with any mental illness).

![Page 1: One in five](images/page1_one_in_five.png)

## Key findings (2025 unless noted)

| Finding | Number |
|---|---|
| Adults with any mental illness in the past year | 20.6% (about 54.6 million) |
| Adults with a serious mental illness | 6.9% (about 18.2 million) |
| Any mental illness, 2021 to 2025 | Stable at about 21%; only 2024 differs significantly from 2025 |
| Serious mental illness, 2021 to 2025 | 7.9% to 6.9%, lower than each of 2021 to 2024 |
| Ages 18 to 25, any mental illness | 33.2% (2021) to 28.6% (2025) |
| Ages 18 to 25, serious mental illness | 16.8% (2021) to 12.1% (2025) |
| Teens 12 to 17, major depressive episode | 20.8% (2021) to 15.1% (2025); 2024 (15.4%) and 2025 are not significantly different |
| Adults with any mental illness who got treatment | 50.9% |
| Adults with a serious mental illness who got treatment | 67.7% |
| Any mental illness, no health coverage | 30.6% treated |
| Serious mental illness, no coverage vs private coverage | 41.6% vs 73.6% treated |
| Any mental illness, no high school diploma vs college graduate | 36.1% vs 58.1% treated |
| Any mental illness, Black adults vs White adults | 40.5% vs 56.7% treated |
| Perceived unmet need for care | 21.4% (any mental illness), 40.5% (serious) |
| Serious mental illness, never sought care though they thought they should | 34.1% |
| Top reasons for not getting care (any mental illness) | Thought they should handle it alone 72.9%; cost 61.4%; did not know how or where 44.9% |

People could give several reasons, so reason percentages add up to more than 100%.

## The four pages

1. **One in five:** how common mental illness is, and the 2021 to 2025 trend, including adults 18 to 25.
2. **Who gets help:** treatment rates by coverage, education, race, age, sex and region, shown with 95% margins.
3. **Why people don't:** the reasons given for not getting care, and the unmet-need figures.
4. **Beyond the US:** Nigeria. Every number carries a reliability tag, because recent national data barely exists.

## Data sources

- **SAMHSA, NSDUH 2025 detailed tables** (estimates and standard errors): https://www.samhsa.gov/data/report/2025-nsduh-detailed-tables
- **Nigeria and international context** (see `data/ng_facts.csv` and `data/ng_compare.csv` for the source and reliability tag on every row): WHO Mental Health Atlas 2024 via Our World in Data; WHO Global Health Observatory; Kakuma et al., Lancet 2011; the Association of Psychiatrists in Nigeria via Leadership; the Nigerian government health plan (2018) as cited by IRB Canada; a Cambridge Global Mental Health article.

The raw SAMHSA files are not stored in this repository. Download them from the link above (HTML zip) to reproduce the analysis.

## Method

The NSDUH detailed tables are published as large HTML files, so the first job was getting them into a usable form.

1. `scripts/index_tables.py` lists all 1,146 tables in the estimate files so the right ones can be chosen.
2. `scripts/parse_nsduh.py` reads 18 chosen tables, pairs each percentage with its standard error (the matching "D" table), and writes one tidy file, `data/nsduh_tidy.csv`.
3. **Validation:** the script prints the totals it parsed and they are checked against SAMHSA's published figures (20.6% any mental illness, 6.9% serious mental illness, 50.9% and 67.7% treated). The run matched all of them.
4. `scripts/findings.py` summarises the tidy file: trends, the highest and lowest groups, and a z-test of whether each gap is larger than the survey noise.
5. `scripts/prep_powerbi.py` produces the five small tables Power BI loads (`data/pb_*.csv`).
6. The report uses those tables and the measures in `dax/measures.md`.

Margins in the charts are 1.96 times the published standard error. The `a` and `b` letters in the trend tables mark a difference from 2025 that is statistically significant at the .05 and .01 levels.

## Limits you should know about

- **Mental illness estimates are modelled, not diagnoses.** SAMHSA's any-mental-illness and serious-mental-illness figures come from a prediction model. The 2021 to 2025 trend tables use the same model for all years, so they are comparable with each other. They are not comparable with figures published in earlier years under the old model.
- **Coverage.** NSDUH covers the civilian, noninstitutionalized population and likely under-counts people without stable housing.
- **Self-reported reasons.** The reasons table records what people said, not necessarily why they did not seek care.
- **Subgroup gaps** are shown with margins. Some groups are small and their margins are wide, so they are not highlighted.
- **Nigeria.** There is no recent national prevalence survey. The comparison of treatment rates (about 20% in Nigeria, from a 2018 government plan whose method is unclear, versus 67.7% in the US) is rough because definitions differ. Nigerian figures come from different sources and years and are tagged by reliability.
- The analysis uses published estimates. It does not use the individual-level public-use file, so it does not re-weight survey responses.

## Repository structure

```
handling-it-alone-mental-health-dashboard/
├── README.md
├── data/        tidy data and the Power BI tables
├── scripts/     Python (standard library only)
├── dax/         measures.md
├── powerbi/     the report and the theme
└── images/      screenshots of the four pages
```

## How to reproduce

1. Download and unzip the SAMHSA HTML files (link above).
2. Open `scripts/parse_nsduh.py` and set `FOLDER` to the unzipped folder.
3. Run `python scripts/parse_nsduh.py`, then `python scripts/prep_powerbi.py`.
4. Open `powerbi/handling_it_alone.pbix`, or load the `pb_*.csv` and `ng_*.csv` files into a new report and add the measures from `dax/measures.md`. Import `powerbi/calm_dusk_theme.json` for the styling.

Python 3.8 or newer. No third-party packages.

## Design notes

Calm, low-contrast colours (soft lavender-grey page, indigo for the main series, amber for people who got help or for the key finding), and one message per page written as a sentence. Margins are shown wherever a comparison is made, and each page carries its caveats in the footer.

## Author

Daniel · [LinkedIn](#) · [Medium article](#)
