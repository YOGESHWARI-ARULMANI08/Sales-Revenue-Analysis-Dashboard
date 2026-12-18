# Sales & Revenue Analysis Dashboard

## Project overview
An interactive dashboard built with Python and Streamlit to analyze sales and revenue data.

## Features
- Upload CSV and Excel files; load a SQLite database file and choose a table.
- KPI cards: total revenue, total orders, units sold, and average revenue per order.
- Monthly revenue trend.
- Sales by category.
- Top 10 products.
- Regional performance.
- Date, category, and region filters.
- View and download filtered records.

## Requirements
- Python 3.9 or later
- Internet connection for the first-time package installation

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `Sales_Revenue_Analysis_Dashboard` folder.
3. Click the folder address bar, type `cmd`, and press Enter.
4. Run these commands one by one:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

5. The dashboard opens in your browser. If it does not, copy the Local URL shown in Command Prompt (usually http://localhost:8501).

## Input file format
The uploaded file should contain these columns:

| Column | Meaning | Example |
|---|---|---|
| Order_Date | Date of order | 2025-01-15 |
| Product | Product name | Headphones |
| Category | Product category | Electronics |
| Region | Sales region | South |
| Quantity | Units sold | 2 |
| Unit_Price | Price per unit | 1500 |
| Sales | Total sales amount | 3000 |

`Sales` is optional if both `Quantity` and `Unit_Price` are present; the app calculates it as Quantity × Unit_Price.

The app also accepts common alternative headings such as Date, OrderDate, Product_Name, Quantity_Sold, UnitPrice, Price, Revenue, and Region_Name.

## Sample dataset
`sample_sales_data.csv` is included so the project can be opened and demonstrated immediately without finding another dataset. It contains fictional demonstration records, not real company sales.

## Project structure
- `app.py` - Streamlit dashboard application
- `sample_sales_data.csv` - sample dataset
- `requirements.txt` - required Python packages
- `README.md` - setup and usage instructions

## Important
For your submission, run the dashboard once and take screenshots of the working dashboard if your submission portal asks for proof. Use your own actual dataset if your instructor has provided one.
