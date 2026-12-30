# Unemployment Analysis in India Using Python

## Project Overview

Unemployment Analysis in India is a data analysis project developed using Python. The project explores unemployment trends across different regions of India and studies changes in unemployment rates during the COVID-19 period.

It uses data cleaning, statistical analysis and data visualization techniques to identify patterns and understand unemployment trends.

## Objectives

- Analyze unemployment rates across different regions of India.
- Clean and preprocess the unemployment dataset.
- Visualize unemployment trends using Python.
- Compare unemployment rates before and after the COVID-19 cutoff.
- Identify monthly and seasonal unemployment patterns.
- Present findings that can help understand employment trends.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Visual Studio Code
- Git and GitHub

## Dataset Description

Dataset used: `Unemployment in India.csv`

The dataset contains information including:

- Region
- Date
- Frequency
- Estimated Unemployment Rate (%)
- Estimated Employed
- Estimated Labour Participation Rate (%)
- Area (Rural/Urban)

Original dataset records: 768

Records after cleaning: 740

## Project Structure

```text
Unemployment_Analysis/
│
├── dataset/
│   └── Unemployment in India.csv
│
├── output/
│   ├── 01_overall_unemployment_trend.png
│   ├── 02_region_comparison.png
│   ├── 03_covid_comparison.png
│   ├── 04_monthly_seasonal_pattern.png
│   ├── 05_year_month_heatmap.png
│   ├── 06_area_comparison.png
│   ├── 07_correlation_heatmap.png
│   ├── cleaned_unemployment_data.csv
│   ├── missing_values_report.csv
│   └── analysis_summary.txt
│
├── unemployment_analysis.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/vivekutturkar/CodeAlpha_Unemployment_Analysis.git
```

### 2. Open the project folder

```bash
cd CodeAlpha_Unemployment_Analysis
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install required libraries

```bash
pip install -r requirements.txt
```

### 6. Run the project

```bash
python unemployment_analysis.py
```

Generated reports and charts will be saved in the `output` folder.

## Analysis and Visualizations

The project generates seven visualizations:

1. Overall Unemployment Trend
2. Region-wise Unemployment Comparison
3. COVID-19 Before and After Comparison
4. Monthly Seasonal Pattern
5. Year-wise Monthly Heatmap
6. Rural and Urban Area Comparison
7. Correlation Heatmap

## Key Findings

Based on the analysis of 740 cleaned records:

- Average unemployment before the COVID-19 cutoff: **9.51%**
- Average unemployment from the cutoff onward: **17.77%**
- Region with the highest average unemployment: **Tripura (28.35%)**
- Highest monthly average unemployment: **April (23.64%)**
- Lowest monthly average unemployment: **July (9.03%)**

The comparison is descriptive and does not independently establish that COVID-19 caused the observed increase.

## Conclusion

This project demonstrates how Python can be used for unemployment data analysis and visualization. It identifies regional differences, monthly patterns and changes in unemployment rates around the COVID-19 period.

The analysis provides useful insights into unemployment trends in India and demonstrates the application of data science libraries in understanding real-world economic data.

## Author

**Vivek Utturkar**

GitHub: https://github.com/vivekutturkar

## License

This project is intended for educational and academic purposes.