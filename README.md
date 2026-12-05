# Used-Car Price Analysis: A Data-Driven Guide for Buyers

**CSC 216 Programming with Python — Course Project**

Team: Alfarouq (data preparation), Khalid (analysis and object-oriented design), Ibrahim (visualization and integration)

## What this project does

The project cleans a public used-car dataset, analyzes asking prices with Pandas and NumPy, and shows the results in four Matplotlib/Seaborn figures. The findings are meant for a **prospective used-car buyer** who wants to judge whether an asking price is reasonable.

**Main question:** Which vehicle characteristics should used-car buyers consider when comparing prices of similar vehicles?

**Supporting questions:**
1. How do model year and kilometers driven relate to prices?
2. How do prices differ by fuel type and transmission?

All results describe **asking prices in historical listings**. They show associations, not causes. Medians are used because prices are strongly right-skewed, and groups with fewer than 30 listings are left out of comparisons.

## Dataset

- **Source:** CarDekho vehicle dataset on Kaggle: https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho
- **File used:** `Car details v3.csv` (8,128 rows, 13 columns; one row is one used-car listing)
- **Source, access date and reuse terms:** see `data/source_and_license.md`
- **Where to put it:** `data/Car details v3.csv`. If this file is not already in the project folder, download it from the Kaggle page above and save it there **with the same file name**. The notebook reads exactly this path.

Prices are in Indian rupees (INR) and are shown in lakh INR in the figures (1 lakh = 100,000 INR).

## Installation

1. Install Python 3 (see the versions used below).
2. Open a terminal **in the project folder** (the folder that contains `analysis.ipynb`).
3. Optional but recommended, create a virtual environment:
   - macOS / Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
   - Windows: `python -m venv .venv` then `.venv\Scripts\activate`
4. Install the packages: `pip install -r requirements.txt`
5. If Jupyter is not installed yet: `pip install notebook`

## How to run

1. Make sure `data/Car details v3.csv` exists (see Dataset).
2. From the project folder, start Jupyter: `jupyter notebook`
3. Open `analysis.ipynb`.
4. Choose **Kernel → Restart Kernel and Run All Cells** (in JupyterLab: **Kernel → Restart Kernel and Run All Cells...**).

The notebook runs from the data to the conclusions in one pass and uses relative paths only, so it must be started from the project folder. Google Colab also works: upload all project files and keep the folder structure.

## Python and package versions

The notebook was run with:

| Package | Version |
|---|---|
| Python | 3.14.6 |
| pandas | 2.3.3 |
| NumPy | 2.5.5 |
| Matplotlib | 3.11.2 |
| seaborn | 0.13.2 |

The first code cell of `analysis.ipynb` prints the versions of the environment it runs in.

## File organization

```
team_project/
├── README.md
├── analysis.ipynb              the complete analysis (run this)
├── data_processing.py          load, validate, clean, create features
├── analysis_tasks.py           classes (AnalysisTask and subclasses) and NumPy functions
├── visualizations.py           the four plotting functions
├── requirements.txt
├── data/
│   ├── source_and_license.md   source, access date and reuse terms
│   └── Car details v3.csv      original data, unchanged
├── outputs/
│   ├── cleaned_data.csv        written by the notebook (Part 1)
│   ├── summary_results.csv     written by the notebook (Part 2)
│   └── figures/
│       ├── price_distribution.png
│       ├── transmission_comparison.png
│       ├── mileage_relationship.png
│       └── buyer_comparison.png
├── report.pdf
└── contribution_and_ai_log.md
```

The course template names the original data file `raw.csv`. We keep the original name `Car details v3.csv` because that is the name the notebook reads. The three modules take the place of the single `analysis_tasks.py` in the template, so that data preparation, analysis and plotting are separate.

## How the notebook is organized

| Part | Content |
|---|---|
| Overview and Setup | Decision, questions, dataset description, imports and package versions |
| Part 1: Data preparation | Checks for columns, types, missing values and duplicates; cleaning with row counts before and after; the derived attribute `model_year_group`; error handling tests; saves `outputs/cleaned_data.csv` |
| Part 2: Analysis | Analysis tasks run through a shared interface (inheritance and polymorphism); NumPy array, vectorized calculations and correlation matrix; grouped price comparisons; error handling tests; saves `outputs/summary_results.csv` |
| Part 3: Visual evidence | Four figures with an interpretation under each; the four images are saved in `outputs/figures/` |
| Part 4: Findings | Three findings, two recommendations, limitations, next step, and a cell that checks the quoted numbers against the saved output |

## Code overview

- **`data_processing.py`**: `load_dataset`, `validate_dataset`, `clean_dataset`, `create_features`. A list holds the required columns, a dictionary holds the expected labels, and sets find missing columns and unexpected labels. A missing file, missing columns, invalid numbers and empty data give clear error messages.
- **`analysis_tasks.py`**: the base class `AnalysisTask` and its subclasses `CategorySummary` and `GroupComparison`, which override `run(data)`. `run_all_tasks()` calls `run` on a mixed list of both. The NumPy functions build a two-dimensional array, compute column statistics, log price, kilometers per year, and the correlation matrix `R = Z^T Z / n`.
- **`visualizations.py`**: `plot_price_distribution`, `plot_price_by_transmission`, `plot_km_vs_price` and `plot_median_price_heatmap`. Each draws with Seaborn on a Matplotlib axes, saves a PNG and returns the figure.

## Troubleshooting

- `ModuleNotFoundError` for `data_processing`, `analysis_tasks` or `visualizations`: Jupyter was not started from the project folder.
- `FileNotFoundError: data/Car details v3.csv`: place the original CSV in `data/` (see Dataset).
- Package errors: check that the virtual environment is active and run `pip install -r requirements.txt` again.

## Contributions and AI use

Each member's implemented and reviewed work, and every AI tool used (purpose, summary of output, what we changed and how we checked it), are recorded in `contribution_and_ai_log.md`.
