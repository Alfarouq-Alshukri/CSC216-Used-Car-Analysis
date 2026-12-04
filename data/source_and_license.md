# CarDekho dataset: source, reuse, and attributes

## Source and downloaded file

- Dataset: [Vehicle dataset](https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho), published by **Nehal Birla** (`nehalbirla`) on Kaggle, describing used-car website data.
- Access date: **26 November 2026**, Asia/Riyadh.
- Downloaded dataset release: **4**, last updated **14 January 2023**, according to [Kaggle's dataset metadata](https://www.kaggle.com/api/v1/datasets/view/nehalbirla/vehicle-dataset-from-cardekho).
- Selected file: **`Car details v3.csv`**. The `v3` in the filename is distinct from the enclosing dataset's release number 4. Other CSVs in the download are not used.
- Download: [Kaggle dataset archive, release 4](https://www.kaggle.com/api/v1/datasets/download/nehalbirla/vehicle-dataset-from-cardekho?datasetVersionNumber=4). Extract only `Car details v3.csv` into this directory if restoring the input.
- Observed structure: **8,128 rows × 13 columns**, **1,041,637 bytes**. Observed years: **1983–2020**. The metadata update date does not establish the dates on which individual listings were collected.
- Original file SHA-256: `1b2a30b2f36fd246366773fe5375399692f1a113890ad2a6d464b8c8deaadadb`.

The notebook reads this local original and does not overwrite it. Its saved outputs show the actual observations and decisions. Run from the project root; install the tested packages with `python3 -m pip install -r requirements.txt` if needed.

## Reuse terms and attribution

The [Kaggle data card](https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho) and metadata report **“Database: Open Database, Contents: Database Contents”**. This is not a public-domain or CC0 declaration.

The database is offered under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/), and its individual contents under the [Database Contents License (DbCL) 1.0](https://opendatacommons.org/licenses/dbcl/1-0/). These permit reuse and modification subject to their terms. ODbL sections 4.2, 4.4, and 4.6 require license notices, share-alike treatment of publicly used derivative databases, and access to the derivative database or its alteration method. DbCL also requires compliance with ODbL.

**Attribution:** This project contains information from Nehal Birla's *Vehicle dataset* on Kaggle, available under ODbL 1.0 with DbCL 1.0 for its contents. Keep these linked notices with the raw CSV. The prepared database `outputs/cleaned_data.csv` is made available under the same database/content terms; its neighboring `README.md` carries the notice. This notice concerns data, not a license declaration for the project's Python code.

The complete alteration method is supplied in `data_processing.py` and demonstrated in `developer1_data_preparation.ipynb`: retain the first complete-record combination, mark the single unit-only power placeholder as missing, and add the documented model-year group. The unmodified input is included for reproducibility. No restriction against this redistribution was found in the cited dataset terms.

## Attributes and measurement units

Descriptions combine the data card's brief column list with direct inspection of this file. The card does not supply a complete v3 data dictionary. In particular, **INR is the project's interpretation of the recorded prices in this India-based dataset**, rather than an explicit currency declaration in the CSV/data card. Values are retained without rescaling. Verify currency with the publisher before claims requiring confirmed currency metadata. Likewise, `year` is treated as the reported vehicle/model year; manufacture versus purchase/registration year is not explicitly resolved by the card.

| Column | Description and units | Preparation and intended use |
|---|---|---|
| `name` | Vehicle description, usually make/model/variant; text | Keep for identifying comparable models; do not assume first token is always the full brand |
| `year` | Reported vehicle year; calendar year | Essential numerical attribute; 1983–2020 in this file |
| `selling_price` | Recorded listing/asking price; interpreted as INR, not lakhs or thousands | Essential numerical attribute; no scaling; not verified completed-sale proceeds |
| `km_driven` | Recorded distance driven; kilometers (km) | Essential numerical attribute; unusual readings retained |
| `fuel` | Fuel category; no unit | Essential categorical attribute: Diesel, Petrol, CNG, LPG |
| `seller_type` | Seller category; no unit | Context: Individual, Dealer, Trustmark Dealer |
| `transmission` | Gearbox category; no unit | Essential categorical attribute: Manual, Automatic |
| `owner` | Ownership-history label; no unit | Context: First, Second, Third, Fourth & Above Owner, or Test Drive Car; not a numeric count |
| `mileage` | Fuel efficiency, with `kmpl` (km/liter) or `km/kg` suffix | Optional raw text; these units must not be pooled without interpretation; missing and reported-zero values retained |
| `engine` | Engine displacement; `CC` (cubic centimeters) suffix | Optional raw text, including missing values |
| `max_power` | Maximum power; `bhp` (brake horsepower) suffix | Optional raw text; one `' bhp'` entry changed to missing; other missing and reported-zero values retained |
| `torque` | Torque and associated engine speed; mixed `Nm` and `kgm` text, with rpm | Optional raw text with varied formats; no unit conversion attempted |
| `seats` | Reported seating capacity; count of seats | Optional numeric attribute; float dtype reflects missing values |
| `model_year_group` | Added ordered category; `1983-2009`, `2010-2014`, `2015-2020` | 1,045 / 2,681 / 3,200 prepared records; exact original year retained |

## Data quality and handoff

Preparation produces **6,926 rows × 14 columns**, removing **1,202 extra exact copies**. There is no VIN or listing ID, so deduplication cannot establish unique physical vehicles. Optional missing counts in the prepared data are mileage 208, engine 208, max_power 206, torque 209, and seats 208; essential attributes and the derived group have no missing values.

Extreme odometer readings, optional zero measurements, mixed specification units, and sparse groups remain documented limitations. CNG (56 rows) and LPG (38 rows) have no Automatic records, so fuel/transmission comparisons must respect observed coverage. The simplest response is to report subgroup counts and compare only overlapping vehicle groups; do not impute absent combinations. Historical asking prices do not describe today's market or establish causal effects.

Developer 2 can load the output from the project root:

```python
import pandas as pd
df = pd.read_csv("outputs/cleaned_data.csv")
```

CSV stores `model_year_group` as text rather than retaining Pandas' ordered categorical dtype. Its labels sort chronologically. To regenerate the output from the original:

```python
from data_processing import load_dataset, clean_dataset, create_features
df = create_features(clean_dataset(load_dataset("data/Car details v3.csv")))
```

The module's guards describe this inspected snapshot; review other versions before accepting new years, categories, or schemas. `validate_dataset(df)` checks only required column presence and nonempty data; `clean_dataset(df)` also validates essential values. Neither cleaning nor feature creation changes the supplied DataFrame.
