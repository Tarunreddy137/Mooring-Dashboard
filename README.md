# ⚓ Mooring Operations — Full-Stack Application

## Stack
| Layer | Technology |
|---|---|
| Frontend | Streamlit 1.35+ |
| Backend API | FastAPI 0.111+ |
| Data layer | Synthetic generators (swap for real DB) |
| Validation | Pydantic v2 |
| Charts | Plotly |

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the FastAPI backend (terminal 1)
uvicorn backend.main:app --reload --port 8000

# 3. Start the Streamlit frontend (terminal 2)
streamlit run frontend/app.py
```

## File Structure
```
mooring_ops/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── core/
│   │   ├── config.py            # Settings / env vars
│   │   └── thresholds.py        # Alert threshold constants
│   ├── services/
│   │   ├── data_generator.py    # Synthetic data (replace with real DB)
│   │   └── alert_engine.py      # Alert classification logic
│   ├── api/v1/
│   │   ├── router.py            # Top-level v1 router
│   │   ├── models/              # Pydantic response models
│   │   │   ├── environment.py
│   │   │   ├── motion.py
│   │   │   ├── tension.py
│   │   │   ├── heatmap.py
│   │   │   ├── docking.py
│   │   │   ├── decision.py
│   │   │   └── jetty.py
│   │   └── routers/             # One router per domain
│   │       ├── environment.py
│   │       ├── motion.py
│   │       ├── tension.py
│   │       ├── heatmap.py
│   │       ├── docking.py
│   │       ├── decision.py
│   │       └── jetty.py
├── frontend/
│   ├── app.py                   # Streamlit entry point (sidebar + routing)
│   ├── utils/
│   │   ├── api_client.py        # HTTP client wrapping backend calls
│   │   ├── styles.py            # Shared CSS + Plotly layout
│   │   └── charts.py            # Reusable chart builders
│   └── pages/
│       ├── 01_environment.py
│       ├── 02_motion.py
│       ├── 03_tensions.py
│       ├── 04_heatmap.py
│       ├── 05_docking.py
│       ├── 06_decision.py
│       └── 07_jetty.py
├── tests/
│   ├── backend/
│   │   └── test_routers.py
│   └── frontend/
│       └── test_api_client.py
├── requirements.txt
└── README.md
```
