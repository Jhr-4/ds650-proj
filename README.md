# DS650 Dashboard

A Dash web app for the DS 650 final project. It uses the Kaggle Superstore sales data and helps a
category manager see which states and sub-categories lose money, and how discounts connect to profit.

## What is in the app

1. Line chart: profit by region over the years
2. Map: profit by state (click a state to filter the other charts)
3. Scatter: average discount vs profit margin, one dot per sub-category
4. **Custom D3 tree** (our own Dash component, in `custom_chart/`): root > category > sub-category.
   Dot color is profit (orange = loss, blue = profit) and dot size is sales. Click a sub-category to filter the line chart and the map.

Controls: region dropdown, order years slider, click a state, click a sub-category, and a "Clear selections" button.
There is also an upload box. Drop in a CSV with these columns and every chart is rebuilt from it:
`Order Date, State, Region, Category, Sub-Category, Sales, Profit, Discount`.

## Requirements

- Python 3.11 and pip
- Git (Git Bash on Windows)
- Node.js and npm **only for custom component development**

## First-Time Setup

Run these commands from the repository root in Git Bash on Windows.
On macOS or Linux, use `python3` to create the environment and
`source .venv/bin/activate` whenever you activate it.

```bash
python -m venv .venv
source .venv/Scripts/activate

python -m pip install -r requirements.txt
python -m pip install -e ./custom_chart
```

## Start the Dashboard

From the repository root, activate the environment if needed and start the app.

```bash
source .venv/Scripts/activate
python dashboard/app.py
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050). Press Ctrl+C in the terminal to stop the dashboard.

The map loads its US shapes from the internet (cdn.plot.ly), so you need to be online to see it.

## Data

`data/superstore.csv` is the Superstore sales dataset from Kaggle (vivek468/superstore-dataset-final).
9,994 rows and 21 columns, and the app uses 8 of them. Cleaning steps in `dashboard/app.py` (`prepare`):
check the required columns, turn `Order Date` into a real date, turn Sales, Profit and Discount into numbers,
drop rows with missing values (none were dropped for this file), and add Year and a state code for the map.

## Modify the Component (Developers Only)

The built files are already committed, so you only need these steps if you change the chart code.

### First-Time Component Setup

Complete the dashboard setup above first. Then run these commands from the
repository root with `.venv` active.

```bash
cd custom_chart
python -m pip install -r requirements.txt
npm ci
npm run build
cd ..
```

### Edit the Component

Edit the React and D3 code in [CustomChartComp.react.js](custom_chart/src/lib/components/CustomChartComp.react.js).
`npm run build` rewrites `custom_chart/custom_chart/CustomChartComp.py` and `custom_chart.min.js`, so commit those too.

### Rebuild and Test

Stop the dashboard first because the standalone demo uses the same port.
From the repository root with `.venv` active, run the following commands.

```bash
cd custom_chart
npm run build
python usage.py
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050) to test the component by itself. Click a dot in the tree and check
that the text below it says which sub-category you selected.

## Hosting (Render)

Create a Render web service from this repo with:

- Build command: `pip install -r requirements.txt && pip install ./custom_chart`
- Start command: `gunicorn dashboard.app:server`

The free tier sleeps, so open the link a few minutes before presenting.
