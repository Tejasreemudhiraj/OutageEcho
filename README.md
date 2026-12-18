# OutageEcho

A beginner-friendly Streamlit prototype for demonstrating memory-assisted incident response with Hindsight.

## Setup (Windows)

1. Install Python 3.12 or 3.13 and VS Code.
2. Extract this ZIP and open the `OutageEcho_Project` folder in VS Code.
3. Open Terminal in VS Code and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and paste your Hindsight API key into `.env`.
5. Start the demo:

```powershell
streamlit run app.py
```

The app opens at http://localhost:8501.

## Important prototype note

The current buttons demonstrate the intended incident-memory flow locally. They do not yet call Hindsight's live `retain`, `recall`, or `reflect` APIs. Verify the API integration before presenting it as a live connection. Never commit `.env` or share your API key.
