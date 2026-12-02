# Public Transport Performance Dashboard (Group 3)

## Project Overview
This project delivers an end-to-end exploratory analysis, cleaned operational dataset, interactive Python Dash analytics application, and academic report for **Group 3 — Public Transport Performance**. The dataset covers **100 scheduled public transport trips** (`TRP001`–`TRP100`) recorded between **January 1, 2025 and July 18, 2025** across five routes (`Route 1` to `Route 5`), two vehicle classes (`Bus` and `Minibus`), and two operating periods (`Peak` and `Off-peak`).

## Objectives
- Inspect and preserve the multi-sheet source workbook (`data/raw/original_dataset.xlsx`) unchanged.
- Conduct a transparent data quality assessment and clean/prepare the Group 3 dataset (`data/processed/cleaned_dataset.xlsx`) without silently dropping valid records.
- Compute descriptive statistics, categorical frequency distributions, and exploratory visualizations in an executable Jupyter Notebook (`notebooks/data_analysis.ipynb`).
- Deliver a modular, responsive, interactive Dash web application (`dashboard/app.py`) with dynamic KPI cards, multi-select filters, five interactive Plotly visualizations, summary tables, and Excel export buttons.
- Summarize the methodology, findings, and evidence-based operational recommendations in a concise academic PDF report (`reports/project_report.pdf`).

## Technologies Used
- **Python 3** — Core programming language
- **Pandas & NumPy** — Data cleaning, transformation, aggregation, and statistical calculations
- **OpenPyXL** — Excel workbook reading and export
- **Plotly (Express & Graph Objects)** — Interactive visualizations
- **Dash & Dash Bootstrap Components** — Modular web dashboard application and responsive layout
- **Matplotlib & Seaborn** — Statistical correlation visualization in EDA
- **Jupyter Notebook (`notebook`, `nbconvert`)** — Reproducible exploratory analysis and documentation
- **ReportLab** — Academic PDF report generation
- **Pytest** — Automated unit, data pipeline, and Dash callback testing

## Project Folder Structure
```text
Public Transport Performance dashboard/
│
├── data/
│   ├── raw/
│   │   └── original_dataset.xlsx        # Original multi-sheet workbook (preserved unchanged)
│   └── processed/
│       └── cleaned_dataset.xlsx         # Cleaned Group 3 dataset, stats, and cleaning log
│
├── notebooks/
│   └── data_analysis.ipynb              # Executed exploratory data analysis notebook
│
├── dashboard/
│   ├── __init__.py
│   ├── app.py                           # Dash initialization, layout, and callbacks
│   ├── data_processing.py               # Loading, validation, cleaning, filtering, KPIs
│   ├── charts.py                        # Reusable Plotly chart builders
│   ├── components.py                    # KPI cards, sidebar filters, and DataTables
│   └── assets/
│       └── style.css                    # Responsive layout and modern typography styles
│
├── reports/
│   └── project_report.pdf               # Academic group project report
│
├── screenshots/                         # Dashboard verification captures
├── tests/
│   └── test_dashboard.py                # Automated functional and callback tests
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation Instructions (Windows 11)
Open PowerShell or Command Prompt in the project root folder and install dependencies:

```powershell
py -m pip install -r requirements.txt
```

## How to Run the Jupyter Notebook
Launch Jupyter Notebook from the project root:

```powershell
py -m notebook notebooks/data_analysis.ipynb
```

Or re-execute the notebook headlessly:

```powershell
py -m nbconvert --to notebook --execute --inplace notebooks/data_analysis.ipynb
```

## How to Launch the Interactive Dash Application
Start the Dash web server from the project root:

```powershell
py dashboard/app.py
```

Once running, open the dashboard in your browser at:

- **Local Dashboard Address:** `http://127.0.0.1:8050`

## Dashboard Features
- **Live KPI Cards:** Total Passengers, On-Time Rate (%), Total Fare Revenue (ETB), and Average Trip Duration (min) with supporting sub-metrics (fuel efficiency and trip counts).
- **Multi-Dimensional Interactive Filters:** Filter simultaneously by **Date Range**, **Route** (`Route 1`–`Route 5`), **Vehicle Type** (`Bus`, `Minibus`), **Peak Period** (`Peak`, `Off-peak`), and **On-Time Status** (`Yes`, `No`), with per-filter **Select All** buttons and a global **Reset All Filters** button.
- **Five Interactive Plotly Visualizations:**
  1. *Total Passengers & Average Load by Route* (horizontal bar chart)
  2. *Trip Duration Distribution by Route* (box plot with individual trip points and outlier hover)
  3. *On-Time vs. Delayed Trips* (stacked bar chart with Route / Peak Period / Vehicle Type switcher)
  4. *Monthly Fare Revenue & On-Time Reliability Trend* (dual-axis bar + line chart)
  5. *Passengers vs. Fare Revenue by Vehicle Type & Punctuality* (interactive scatter plot)
- **Summary Statistics & Trip Explorer Tabs:** Live-updating numerical descriptive statistics, route/peak frequency tables, and a sortable/filterable Trip Records DataTable.
- **Excel Export & Resilience:** Download either the currently filtered slice (`filtered_public_transport_data.xlsx`) or the full cleaned dataset (`cleaned_dataset.xlsx`), backed by loading spinners and clean empty-state alerts.

## Running Automated Tests
Verify data integrity, KPI calculations, chart rendering, filter callbacks, and Excel downloads:

```powershell
py -m pytest -v
```
