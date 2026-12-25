<div align="center">

<img src="frontend/icons/icon-192.png" width="96" alt="UrbanNoiseNet icon">

# UrbanNoiseNet

**Listen to the city. Classify the noise.**

Record 4 seconds on your phone to find out what is making the noise and how loud it is.

[![Live app](https://img.shields.io/badge/Live_App-Open-3de6d0?style=for-the-badge)](https://urbannoisenet-app.vercel.app)
[![API docs](https://img.shields.io/badge/API_Docs-Swagger-009688?style=for-the-badge)](https://urbannoisenet-backend.onrender.com/docs)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-PWA-F7DF1E?logo=javascript&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-a78bfa)

</div>

> The server runs on a free plan, so the first request after a quiet period can take about a minute.

---

## Contents

[Features](#features) · [How it works](#how-it-works) · [Model](#model-performance) · [Tech stack](#tech-stack) · [Getting started](#getting-started) · [API](#api-reference) · [Privacy](#privacy) · [Roadmap](#roadmap)

## Features

| | Feature | What it does |
|---|---|---|
| 🎙️ | **Sound identification** | Recognises 10 common city sounds and shows the top matches |
| 📏 | **Loudness estimate** | A-weighted levels in dB(A), with per-phone calibration |
| 🗺️ | **Community map** | Opt-in, anonymous noise readings |
| 🚦 | **Zone limits** | Compares a reading with the day or night limit of a mapped zone |
| 📣 | **Complaints** | Citizens file and track them; officers update the status |
| 🔐 | **Accounts** | Email or Google sign-in through Firebase |
| 📱 | **Installable** | Works as an app on your phone's home screen |

> **Demonstration screens:** the analytics charts, map sensors, e-challans and dispatch console use sample data. No fine is issued and no unit is dispatched.

## How it works

```mermaid
flowchart LR
    A["Phone microphone"] --> B["Web app<br/>(Vercel)"]
    B -->|WAV clip| C["FastAPI server<br/>(Render)"]
    C --> D["Sound classifier"]
    C --> E["Loudness meter"]
    C <--> F[("Turso database")]
    B <--> G["Firebase sign-in"]
    D --> H["Result"]
    E --> H
    H --> B
```

1. The app records a short clip and converts it to WAV.
2. The server splits it into overlapping 2-second windows.
3. The model scores each window and averages the scores.
4. Confidence is calibrated, and unclear results are marked **Not sure**.
5. The loudness is estimated and checked against the local zone limit.

## Model performance

Histogram gradient boosting trained on [UrbanSound8K](https://urbansounddataset.weebly.com/urbansound8k.html), using log-mel, MFCC, spectral and chroma features.

| Metric | Value |
|---|---|
| Mean accuracy (official 10-fold cross-validation) | **73.96%** (± 6.69) |
| Clips evaluated | 8,732 |
| Calibration error, before → after | 0.111 → 0.022 |
| Model file size | 5.46 MB |

<details>
<summary><b>Results for each class</b></summary>

| Class | Precision | Recall | F1 | Clips |
|---|---|---|---|---|
| Air conditioner | 0.67 | 0.44 | 0.54 | 1,000 |
| Car horn | 0.93 | 0.82 | 0.87 | 429 |
| Children playing | 0.73 | 0.88 | 0.80 | 1,000 |
| Dog bark | 0.77 | 0.86 | 0.81 | 1,000 |
| Drilling | 0.72 | 0.81 | 0.76 | 1,000 |
| Engine idling | 0.64 | 0.63 | 0.64 | 1,000 |
| Gun shot | 0.93 | 0.92 | 0.92 | 374 |
| Jackhammer | 0.65 | 0.54 | 0.59 | 1,000 |
| Siren | 0.83 | 0.81 | 0.82 | 929 |
| Street music | 0.72 | 0.85 | 0.78 | 1,000 |

</details>

## Noise limits

Based on India's Noise Pollution (Regulation and Control) Rules, 2000. For guidance only; check the current rules for your state.

| Zone | Day (6 am to 10 pm) | Night (10 pm to 6 am) |
|---|---|---|
| Industrial | 75 dB(A) | 70 dB(A) |
| Commercial | 65 dB(A) | 55 dB(A) |
| Residential | 55 dB(A) | 45 dB(A) |
| Silence | 50 dB(A) | 40 dB(A) |

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | HTML, CSS, JavaScript, Leaflet |
| Backend | Python, FastAPI, librosa, scikit-learn |
| Data and sign-in | Turso, Firebase Authentication |
| Hosting | Vercel (frontend), Render (backend) |

## Project structure

```text
├── backend/
│   ├── main.py          # API and /classify
│   ├── auth.py          # accounts and roles
│   ├── civic.py         # map, zones, complaints, analytics
│   ├── features.py      # audio features
│   ├── acoustics.py     # loudness measurement
│   ├── train_model.py   # model training
│   └── test_*.py        # tests
├── frontend/
│   ├── index.html       # the web app
│   ├── sw.js            # service worker
│   └── manifest.webmanifest
└── render.yaml
```

## Getting started

You need Python 3.12 and Git.

```bash
git clone https://github.com/TECH-SUGATA/urbannoisenet-full--app.git
cd urbannoisenet-full--app/backend
pip install -r requirements.txt
uvicorn main:app --reload
```

In `frontend/index.html`, set `window.URBANNOISENET_API` to `http://localhost:8000`. Then, in a second terminal from the project folder:

```bash
cd frontend
python -m http.server 5500
```

Open http://localhost:5500

### Server settings

| Variable | Purpose |
|---|---|
| `TURSO_DATABASE_URL`, `TURSO_AUTH_TOKEN` | Database connection |
| `JWT_SECRET` | Signs login tokens (32+ characters) |
| `OFFICER_CODE` | Code for becoming an officer |
| `FIREBASE_PROJECT_ID` | Turns on Firebase sign-in |
| `ALLOWED_ORIGINS` | Websites allowed to call the API |

Without database settings, sound classification still works; accounts, map and complaints do not.

### Deploy

| Service | Root Directory | Notes |
|---|---|---|
| Render | `backend` | Set `PYTHON_VERSION` to `3.12.3` |
| Vercel | `frontend` | Framework preset: Other |

### Train and test

From `backend/`:

```bash
pip install -r requirements-dev.txt
python train_model.py /path/to/UrbanSound8K
pytest
```

One older test still expects the previous model and currently fails.

## API reference

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/health` | Public | Server and model status |
| POST | `/classify` | Public | Classify a WAV clip (form field `file`) |
| GET | `/map/cells`, `/events` | Public | Community readings |
| DELETE | `/readings/{id}` | Sharer or officer | Remove a reading |
| GET | `/zones`, `/zones/limits` | Public | Zones and limits |
| POST, DELETE | `/zones`, `/zones/{id}` | Officer | Manage zones |
| POST | `/complaints` | Signed in | File a complaint |
| GET | `/complaints/mine` | Signed in | Your complaints |
| GET, PATCH | `/complaints`, `/complaints/{id}` | Officer | Review complaints |
| GET | `/analytics` | Officer | Summary of readings |

## Privacy

- Audio is processed to produce a result and is not stored.
- Readings are shared only if you opt in, with the location rounded to about 100 m.
- Complaints are saved with your account and the location you provide.

## Troubleshooting

| Problem | What to do |
|---|---|
| **Demo result** appears | The values are random. Allow the microphone, wait a minute, and try again |
| First request is slow | The free server is waking up |
| Level seems wrong | Calibrate with a sound level meter |

## Roadmap

- [ ] Replace sample data with live data
- [ ] Show an error instead of random demo results
- [ ] Add rate limiting to `/classify`
- [ ] Improve accuracy on air conditioner and other weak classes

## Acknowledgments

J. Salamon, C. Jacoby and J. P. Bello, *A Dataset and Taxonomy for Urban Sound Research*, ACM Multimedia 2014.

## Author

**Sugata Nayak** · [@TECH-SUGATA](https://github.com/TECH-SUGATA)

Released under the [MIT License](LICENSE).
