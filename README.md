# DS650 Dashboard

This is our DS 650 final project. It is a Dash web app that uses the Kaggle Superstore sales data.
It helps a category manager find where Superstore loses money and how discounts connect to profit.

Live app: https://ds650-proj.onrender.com (the free plan sleeps, so the first load can be slow)

Team: Jia Dodeja, Jay Rana and Paridhi Bhardwaj (NJIT, DS 650)

## What is in the app

There are four charts. They all use the same filtered data.

1. Line chart: profit by year for each region.
2. Map: profit by state. Click a state to filter the other charts. Click the same state again to clear it.
3. Scatter plot: average discount and profit margin, one dot for each sub-category. The sub-category you click in the tree gets a black ring.
4. Tree: this is our own chart. It is a custom Dash component made with React and D3 (the code is in `custom_chart/`). It shows the root, the categories and the sub-categories. Orange is a loss and blue is a profit. Click a sub-category to filter the line chart and the map. Click empty space to clear it.

The Region menu and the Years slider filter all four charts. Changing either one clears a clicked state.
The chart titles are worked out from the data, so they change when you click.

### Upload your own file

The upload box takes a CSV file. It needs the same 21 columns as `data/superstore.csv`.
If a column is missing, the app says which one and keeps the old data.
Rows with bad values are dropped, and the app says how many.

## Requirements

- Python 3.11 or newer (we used 3.14)
- Git
- Node.js and npm, only if you change the tree chart

## Setup

Run these from the main folder of the repo.

Windows (PowerShell):

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install ./custom_chart
```

Mac or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install ./custom_chart
```

In Git Bash on Windows, activate with `source .venv/Scripts/activate`.

## Run the app

```
python dashboard/app.py
```

Open http://127.0.0.1:8050 in your browser. Press Ctrl+C in the terminal to stop it.

The map loads its shapes from the internet (cdn.plot.ly), so you need to be online to see it.

## Data

`data/superstore.csv` is the Superstore dataset on Kaggle by vivek468
(https://www.kaggle.com/datasets/vivek468/superstore-dataset-final).
It has 9,994 rows and 21 columns, from 2014 to 2017. The app uses 8 of the columns.

License: Kaggle lists it as "Other (specified in description)". The uploader says they do not own the data,
found it on the Tableau website and share it for educational purposes only.

The cleaning is in the `clean_data` function in `dashboard/app.py`. It does this:

- checks that all 21 columns are there
- turns Sales, Quantity, Discount and Profit into numbers, and Order Date and Ship Date into dates
- drops a row if it has an empty value, a negative Sales, a negative or non-whole Quantity, or a Discount outside 0 to 1 (no rows were dropped for our file)
- adds Order Year, which is the year of Order Date

After that the app keeps only the 8 columns the charts use: Order Year, Region, State, Category,
Sub-Category, Sales, Profit and Discount. The state codes for the map and the profit margin are worked out in the charts.

## Change the tree chart (only if you need to)

The built files are already in the repo, so you only need this if you change the chart code.
You need Node.js and npm for it.

From the main folder, with `.venv` active:

```
cd custom_chart
python -m pip install -r requirements.txt
npm ci
```

Edit the React and D3 code in
[CustomChartComp.react.js](custom_chart/src/lib/components/CustomChartComp.react.js).
Then build it:

```
npm run build
```

This rewrites `custom_chart/custom_chart/CustomChartComp.py` and `custom_chart.min.js`, so commit those too.
If you only changed the JavaScript, `npm run build:js` is enough.

After a build, install the package again so the app uses the new file:

```
cd ..
python -m pip install ./custom_chart --force-reinstall --no-deps
```

To test the tree by itself, stop the dashboard first (both use port 8050), then run:

```
cd custom_chart
python usage.py
```

Open http://127.0.0.1:8050 and click a dot in the tree. The text below it should say which sub-category you selected.

## Hosting (Render)

The live app runs on Render. The settings are:

- Build command: `pip install -r requirements.txt && pip install ./custom_chart`
- Start command: `gunicorn dashboard.app:server`

The free plan goes to sleep when nobody uses it. Open the link a few minutes before you present.
