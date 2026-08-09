# Installation Instructions

Tested on Windows 10, Python 3.12

```powershell
py -3.12 -m venv .venv
".venv/Scripts/Activate"
pip install -r requirements.txt
```

# Running Instructions

## Backend (run first)

```powershell
uvicorn backend:app --reload --port 8000
```

## Frontend

```powershell
streamlit run frontend.py --server.headless true
```

# Repository Plan

[Repository_Plan.md](Repository_Plan.md)