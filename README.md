# Sales & Revenue Analysis Dashboard

An interactive dashboard built with **Python, Streamlit, Pandas and Plotly** to explore sales performance and revenue data.

## Features

- Upload sales data from CSV or Excel (`.xlsx`, `.xls`).
- KPI cards for total revenue, units sold, total orders and average order value.
- Monthly revenue trend.
- Category-wise revenue breakdown.
- Top 10 products by revenue.
- Revenue by region.
- Interactive filters for date range, products, categories and regions.
- View and download filtered sales records.
- Includes a sample dataset so the dashboard can be demonstrated immediately.

## Project structure

```text
sales_revenue_dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    └── sample_sales_data.csv
```

## 1. Requirements

- Python 3.9 or later
- pip

## 2. Run locally

Open a terminal in this project folder and run:

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

Start the dashboard:

```bash
streamlit run app.py
```

The app will open in your browser. If it does not, open the local URL shown in the terminal (usually `http://localhost:8501`).

## 3. Upload your own data

Use the sidebar uploader to select a CSV or Excel file.

The dashboard recognizes common variations of these column names. The minimum required fields are:

| Required field | Example |
|---|---|
| Order Date | 2026-01-15 |
| Product | Laptop |
| Quantity | 2 |
| Unit Price | 45000 |

Optional fields: `Order ID`, `Category`, `Region`, and `Revenue`.

If `Revenue` is not provided, it is calculated as `Quantity × Unit Price`. If optional fields are missing, the app supplies default values.

## 4. Publish on GitHub

1. Create a new **Public** repository on GitHub.
2. Extract this ZIP file.
3. Open a terminal inside the extracted `sales_revenue_dashboard` folder.
4. Run:

```bash
git init
git add .
git commit -m "Add Sales and Revenue Analysis Dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the example GitHub URL with your own repository URL.

## 5. Deploy for a public app link (Streamlit Community Cloud)

1. Sign in to Streamlit Community Cloud using your GitHub account.
2. Choose **Create app** and select your public repository.
3. Set the branch to `main` and the main file path to `app.py`.
4. Click **Deploy**.
5. After deployment, Streamlit provides a public app URL that you can share.

## Dataset note

`data/sample_sales_data.csv` is synthetic sample data created for demonstrating the dashboard. Replace it with your own authorized dataset for a real business analysis.

## Technologies used

- Python
- Streamlit
- Pandas
- Plotly
- OpenPyXL
