# DS650 Dashboard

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

## Modify the Component (Developers Only)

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

Edit the React component in [CustomChartComp.react.js](custom_chart/src/lib/components/CustomChartComp.react.js).

### Rebuild and Test

Stop the dashboard first because the standalone demo uses the same port.
From the repository root with `.venv` active, run the following commands.

```bash
cd custom_chart
npm run build
python usage.py
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050) to test the component independently.
Type in the input field and check that the text below it updates.
