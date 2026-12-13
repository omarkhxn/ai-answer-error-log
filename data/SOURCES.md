# Data sources

All files were downloaded on **2026-12-10** (about 13:47 UTC) and saved in `data/raw/`. `download.py` repeats the downloads. A second download on the same day was byte-identical.

**One change to the pay gap files:** the original files have a `ResponsiblePerson` column holding a named person (and sometimes an email address) for each employer. That is personal data about individuals, and the Open Government Licence does not cover personal data, so I blank that one column (`redact_responsible_person` in `download.py`). Nothing else in the files changes, and no check or number uses that column. The bytes and SHA-256 below are for the redacted copies. For the originals, the SHA-256 values were 716d65c9a8a0e4a98eba7f4c09466a82fc1e4b86cb311dd010ce0b03234a86e6 (2023), f51f7f837dd724cd6f8aec43594fa70492da89f60b3847477df9f6d42802c269 (2024) and 0b1db4e99f29aecd052cbdff19c5b6090b33521ee98b222fda3a5be73f5775e2 (2025). Both sources are updated over time, so a later download will not match the numbers in this project.

Licence: both sites state the Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Contains public sector information licensed under the OGL v3.0.

## 1. UK gender pay gap reporting (GOV.UK, Government Equalities Office)

Landing page: https://gender-pay-gap.service.gov.uk/viewing/download

| File | Exact URL | Bytes | Rows | SHA-256 |
|---|---|---|---|---|
| `gpg_2023.csv` | https://gender-pay-gap.service.gov.uk/viewing/download-data/2023 | 4,090,345 | 11,169 | 179a464e01ebd1af6167fb49e7d46d2eead3c7c56aac417a44b5f9a80824dae2 |
| `gpg_2024.csv` | https://gender-pay-gap.service.gov.uk/viewing/download-data/2024 | 4,137,090 | 11,316 | 5866a221719aa559d426f1e2f2e7797b4b22a824bcc64b97bcd8372dbaf43cba |
| `gpg_2025.csv` | https://gender-pay-gap.service.gov.uk/viewing/download-data/2025 | 4,096,394 | 11,208 | 61ede1e42662be33f7eaad5ee251eae1b3f4e5a8856bf1222ce8a238a037709e |

Notes from reading the files (not from outside sources):

- One row per employer per year. The year in the URL is the pay snapshot year (5 April). The `DueDate` column in the "2024" file is 2025/04/05 or 2025/03/31, so that file holds reports due in spring 2025.
- `DateSubmitted` in the 2025 file runs to 2026/12/09. Late reports keep arriving, so late-filer counts (Q11) move over time.
- Pay gap columns are percentages: positive means men's pay is higher. `DiffMedianBonusPercent` has values from -7,729,900 to 100 (see Q4).
- `SicCodes` can hold several codes separated by a comma and a line break. Codes with a leading zero have lost it (for example `1470`, which should be `01470`).
- `EmployerSize` is a band, not a headcount: Less than 250, 250 to 499, 500 to 999, 1,000 to 4,999, 5,000 to 19,999, 20,000 or more.
- The question files use the 2024 file unless the question names another year.

## 2. ONS retail sales (Office for National Statistics, dataset DRSI, release date 20-11-2026)

| File | Exact URL | Series | Bytes | SHA-256 |
|---|---|---|---|---|
| `ons_retail_j5ek.csv` | https://www.ons.gov.uk/generator?format=csv&uri=/businessindustryandtrade/retailindustry/timeseries/j5ek/drsi | J5EK: retail sales volume, seasonally adjusted, all retailers including fuel, index (base year = 100). Annual, quarterly and monthly rows in one file | 9,541 | 925be85e4a9e0bea643e5e1fb1366117ee7dd95b122c1d73bde8506c8bcc0844 |
| `ons_retail_j5ec_mom.csv` | https://www.ons.gov.uk/generator?format=csv&uri=/businessindustryandtrade/retailindustry/timeseries/j5ec/drsi | J5EC: same measure, month on previous month, % change. Monthly rows only | 6,647 | 11ea91e16d4259e412d48cd764a8495dc3111e83b3995b97373962787a07e6d8 |

Series pages: https://www.ons.gov.uk/businessindustryandtrade/retailindustry/timeseries/j5ek/drsi and https://www.ons.gov.uk/businessindustryandtrade/retailindustry/timeseries/j5ec/drsi. Next ONS release stated in the file: 18 December 2026.

## 3. Not from these sources

The SIC division names in `checks.py` (for example 41 = Construction of buildings) come from the standard UK SIC 2007 list and are used only as labels for the 2-digit codes.
