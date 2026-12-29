# Public injection molding observations

Version 1 contains six historical observations from three European manufacturing sites that use plastic injection molding. The UTF-8 [CSV](injection_molding_v1.csv) is small enough to inspect in a spreadsheet and can be parsed directly in Python. It contains factual values transcribed from first-party public disclosures. Each row links to the original source and gives a page or section.

| Manufacturer and site | Observations | Primary source |
|---|---|---|
| BURY, Mielec, Poland | Plastic waste reused in 2020 and 2021 | [2020–2021 sustainability report, p. 34](https://www.bury.com/wp-content/uploads/2023/01/Sustainability-report-2020-2021.pdf#page=34) |
| H&K Müller, Engelskirchen, Germany | Approximate annual production waste recycled, with reporting year unspecified | [Recycled plastics in injection molding](https://www.hk-mueller.de/en/recycled-plastics/), [company location](https://www.hk-mueller.de/en/legal-notice/) |
| TSUBAKI KABELSCHLEPP, Wenden-Gerlingen, Germany | Own injection molding scrap generated in 2021 and 2022, and regranulate used in 2022 | [2022 sustainability report, p. 40](https://tsubaki-kabelschlepp.com/fileadmin/pdf/csr-sustainability/sustainability-report_2022.pdf#page=40), [report scope, p. 46](https://tsubaki-kabelschlepp.com/fileadmin/pdf/csr-sustainability/sustainability-report_2022.pdf#page=46) |

## How to read the CSV

- `observation_id` is the stable row identifier. The site and `process` describe the observation's manufacturing context.
- `metric` distinguishes generation, internal reuse, recycling and regranulate use. Compare like metrics with like reporting boundaries. The scrap generated and regranulate used at TSUBAKI have different boundaries because regranulate came from more than one site.
- `reported_mass` and `reported_unit` preserve the published amount and unit, with decimal and grouping punctuation standardized. `mass_kg` converts tonnes to kilograms using 1 t = 1,000 kg. `explicitly_approximate` flags an approximation stated by the publisher. A `false` flag carries the precision of the original report.
- `period_basis` identifies a named `reporting_year` or an `annual_year_unspecified` estimate. A blank year, polymer family or contamination field means the source did not give that value for the observation.
- `source_url`, `source_locator` and `notes` preserve traceability and interpretation. The linked reports remain with their publishers. The CSV contains selected factual fields only.

These company-reported aggregates support a small classroom analysis. Open **Knowledge → Industry data** in the workspace to filter observations by manufacturer and inspect each source. The read-only `GET /api/industry-data` endpoint serves this CSV from the repository without Firebase. Prospective matching still requires current lot quantities, confirmed resin and contamination measurements, and receiver authorization. Keep these observations outside marketplace listings, live supply inputs and verified decision evidence.

Run `python -m unittest discover -s data/validation` from the repository root to check the file.
