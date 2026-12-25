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

[Features](#features) · [How it works](#how-it-works) · [Training](#model-training) · [Performance](#model-performance) · [Tech stack](#tech-stack) · [Getting started](#getting-started) · [API](#api-reference) · [Privacy](#privacy) · [Roadmap](#roadmap)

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

## Model training

```mermaid
flowchart LR
    A["UrbanSound8K<br/>8,732 clips"] --> B["2 s windows<br/>1 s step"]
    B --> C["Add noisy copies<br/>(training only)"]
    C --> D["286 audio features"]
    D --> E["Gradient boosting"]
    E --> F["10-fold testing"]
    F --> G["Confidence calibration"]
    G --> H["Saved model"]
```

### 1. Data preparation

- Audio is resampled to 22,050 Hz mono, using up to 4 seconds per clip.
- Each clip is cut into overlapping 2-second windows.
- Each training window gets one extra copy with white or pink noise (8 to 25 dB signal-to-noise), to copy real street recordings. Test data is never changed.

### 2. Features (286 per window)

Every window is first scaled to the same loudness, so the model learns the sound and not the volume.

| Feature group | Values |
|---|---|
| Log-mel spectrogram (64 bands, mean and spread) | 128 |
| MFCC (40 coefficients, mean and spread) | 80 |
| MFCC change over time (first 20) | 40 |
| Spectral contrast | 14 |
| Chroma | 12 |
| Centroid, bandwidth, roll-off, flatness, zero crossings, energy | 12 |

### 3. Classifier

`HistGradientBoostingClassifier` with 300 iterations, learning rate 0.08, L2 regularisation 1.0 and balanced class weights.

### 4. Evaluation

The model is tested with the dataset's **official 10 folds**: it trains on nine and is scored on the one it has not seen. A clip's answer is the average of its windows, the same way the server works.

### 5. Calibration

Temperature scaling (T = 1.84) makes the confidence score more trustworthy. Calibration error fell from 0.111 to 0.022.

## Model performance

| Metric | Value |
|---|---|
| Mean accuracy | **73.96%** (± 6.69) |
| Clips evaluated | 8,732 |
| Classes | 10 |
| Model file size | 5.46 MB |

**Strongest:** gun shot (F1 0.92) and car horn (0.87). **Weakest:** air conditioner (0.54) and jackhammer (0.59).

<details>
<summary><b>Accuracy for each fold</b></summary>

| Fold | Accuracy | |
|---|---|---|
| 1 | 69.19% | █████████████████████ |
| 2 | 65.65% | ████████████████████ |
| 3 | 61.95% | ███████████████████ |
| 4 | 72.42% | ██████████████████████ |
| 5 | 85.90% | ██████████████████████████ |
| 6 | 76.18% | ███████████████████████ |
| 7 | 77.21% | ███████████████████████ |
| 8 | 74.81% | ██████████████████████ |
| 9 | 75.37% | ███████████████████████ |
| 10 | 80.88% | ████████████████████████ |

</details>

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

**Machine learning and audio**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![scikit](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![librosa](https://img.shields.io/badge/librosa-audio-4B8BBE?style=flat-square)
![NumPy](https://img.shields.io/badge/NumPy-arrays-013243?style=flat-square&logo=numpy&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-training-150458?style=flat-square&logo=pandas&logoColor=white)

**Backend**

![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?style=flat-square&logo=fastapi&logoColor=white)
![Uvicorn](https://img.shields.io/badge/Uvicorn-ASGI-2F9E44?style=flat-square)
![Turso](https://img.shields.io/badge/Turso-database-1EBC8F?style=flat-square)
![JWT](https://img.shields.io/badge/JWT-auth-000000?style=flat-square&logo=jsonwebtokens&logoColor=white)

**Frontend**

![HTML5](https://img.shields.io/badge/HTML5-app-E34F26?style=flat-square&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-styling-1572B6?style=flat-square)
![JavaScript](https://img.shields.io/badge/JavaScript-vanilla-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?style=flat-square&logo=leaflet&logoColor=white)
![Firebase](https://img.shields.io/badge/Firebase-Auth_10.12-DD2C00?style=flat-square&logo=firebase&logoColor=white)
![PWA](https://img.shields.io/badge/PWA-installable-5A0FC8?style=flat-square&logo=pwa&logoColor=white)

**Hosting**

![Render](https://img.shields.io/badge/Render-backend-46E3B7?style=flat-square&logo=render&logoColor=black)
![Vercel](https://img.shields.io/badge/Vercel-frontend-000000?style=flat-square&logo=vercel&logoColor=white)

| Part | Tool | Used for |
|---|---|---|
| Audio capture | MediaRecorder, Web Audio API | Record and convert to 22,050 Hz mono WAV |
| API | FastAPI, Uvicorn | Serve classification and community features |
| Audio processing | librosa, NumPy | Features and A-weighted loudness |
| Model | scikit-learn, joblib | Train, save and load the classifier |
| Database | Turso over HTTP (httpx) | Users, readings, zones, complaints |
| Sign-in | Firebase Authentication, PyJWT | Verify who the user is |
| Maps | Leaflet, OpenStreetMap, Nominatim, Overpass | Map, place search and noise estimates |
| Offline shell | Service worker | Open the app with a weak connection |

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
