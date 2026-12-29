# Unemployment Analysis with Python

A complete Exploratory Data Analysis (EDA) project for unemployment-rate data.

## 1. Requirements
- Python 3.10 or newer
- Visual Studio Code
- Your unemployment CSV dataset

## 2. Folder setup
Copy your CSV file into the `dataset` folder. The script automatically selects the first CSV found there.

```text
Unemployment_Analysis_VSCode/
├── dataset/
│   └── Unemployment in India.csv
├── output/
├── unemployment_analysis.py
├── requirements.txt
└── README.md
```

## 3. Open in VS Code
1. Extract this ZIP file.
2. In VS Code choose **File > Open Folder** and select `Unemployment_Analysis_VSCode`.
3. Open **Terminal > New Terminal**.
4. Check Python is available:

```bash
python --version
```

## 4. Create and activate a virtual environment (recommended)

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

## 5. Install libraries

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 6. Add your dataset
Place the CSV file in `dataset/`. The commonly used Kaggle Unemployment in India dataset has columns similar to:
- Region
- Date
- Estimated Unemployment Rate (%)
- Estimated Employed
- Estimated Labour Participation Rate (%)
- Area

The script also recognizes several common alternative column names.

## 7. Run

```bash
python unemployment_analysis.py
```

## 8. Results
The `output` folder will contain:
- `cleaned_unemployment_data.csv`
- `missing_values_report.csv`
- `analysis_summary.txt`
- Overall unemployment trend chart
- Region-wise comparison chart
- COVID-19 before/after comparison chart
- Monthly seasonal pattern chart
- Year-month heatmap
- Area comparison chart (if Area/Sector is present)
- Correlation heatmap (if enough numeric columns are present)

## 9. Important interpretation notes
- The script uses 25 March 2020 as a reference cutoff for a descriptive COVID-period comparison.
- A before/after difference does not prove COVID-19 was the sole cause.
- A monthly average across years is an exploratory seasonal indicator. Check the year-month heatmap before claiming a recurring seasonal pattern.
- Unemployment rate should be interpreted alongside labour-force participation and employment estimates.

## 10. Troubleshooting
- **No CSV found:** place the dataset in the `dataset` folder, not the project root.
- **Required column not found:** check the printed column names. Your file must include a date, a region/state field, and an unemployment-rate field.
- **ModuleNotFoundError:** activate the virtual environment and run `pip install -r requirements.txt`.
