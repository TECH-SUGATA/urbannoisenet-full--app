<div align="center">

<img src="frontend/icons/icon-192.png" width="96" alt="UrbanNoiseNet icon">

# UrbanNoiseNet

**Listen to the city. Classify the noise.**

An AI noise companion for your phone: it identifies city sounds, estimates how loud they are,<br>warns you about important ones and turns your readings into a report.

[![Live app](https://img.shields.io/badge/Live_App-Open-6fd3c0?style=for-the-badge)](https://urbannoisenet-app.vercel.app)
[![API docs](https://img.shields.io/badge/API_Docs-Swagger-009688?style=for-the-badge)](https://urbannoisenet-backend.onrender.com/docs)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-PWA-F7DF1E?logo=javascript&logoColor=black)
![ONNX Runtime](https://img.shields.io/badge/ONNX_Runtime-1.32.0-005CED?logo=onnx&logoColor=white)
![Accuracy](https://img.shields.io/badge/Accuracy-78.08%25-6fd3c0)
![Tests](https://img.shields.io/badge/Tests-43_passing-2ea44f)
![License](https://img.shields.io/badge/License-MIT-a78bfa)

</div>

> The server runs on a free plan, so the first request after a quiet period can take about a minute.

---

## Contents

[Screenshots](#screenshots) · [Features](#features) · [How it works](#how-it-works) · [Training](#model-training) · [Performance](#model-performance) · [Tech stack](#tech-stack) · [Getting started](#getting-started) · [API](#api-reference) · [Privacy](#privacy) · [Author](#author)

## Screenshots

<div align="center">

| Home | Tools | Sound Guard | Developer |
|:---:|:---:|:---:|:---:|
| <img src="docs/screenshots/home.png" width="200" alt="Home screen with the Start button"> | <img src="docs/screenshots/more.png" width="200" alt="More menu with tool tiles"> | <img src="docs/screenshots/sound-guard.png" width="200" alt="Sound Guard screen"> | <img src="docs/screenshots/developer.png" width="200" alt="Developer page"> |

</div>

## Features

### Identify and measure

| | Feature | What it does |
|---|---|---|
| 🎙️ | **Sound identification** | Recognises 10 common city sounds from a 4-second clip and shows the top matches |
| 👂 | **Wider listening** | YAMNet's 521 everyday sounds run in the browser to show what else was heard |
| 🌊 | **Live spectrum** | Bars move with the sound while you record |
| 📏 | **Loudness estimate** | A-weighted levels in dB(A), with per-phone calibration |
| 🩺 | **Hearing safety** | Estimates how long a loud level is safe, based on the NIOSH 85 dB(A) limit |

### Smart tools

| | Feature | What it does |
|---|---|---|
| 🛡️ | **Sound Guard** | Listens continuously and alerts you to sirens, smoke alarms, horns, crying, doorbells and more |
| 📈 | **Live decibel meter** | Real-time graph, loudness vibration alert and a 30-second quiet check for sleep, study and talking |
| 📓 | **Noise diary** | Your readings, trends and most frequent sounds, with CSV export |
| 📄 | **Noise report** | A printable or PDF summary of your readings |
| 🖼️ | **Share card** | A result image to save or share, without your location |

### Community

| | Feature | What it does |
|---|---|---|
| 🗺️ | **Community map** | Opt-in, anonymous noise readings |
| 🚦 | **Zone limits** | Compares a reading with the day or night limit of a mapped zone |
| 📣 | **Complaints** | Report a result in one tap, then track it; officers update the status |
| 🔐 | **Accounts** | Email or Google sign-in through Firebase |
| 📱 | **Installable** | Works as an app on your phone's home screen, in light and dark mode |

> [!NOTE]
> The analytics charts, map sensors, e-challans and dispatch console are **demonstration screens** with sample data. No fine is issued and no unit is dispatched. If a recording fails, the app shows a random result clearly marked **Demo result**.

> [!IMPORTANT]
> Decibel values are phone estimates, not certified measurements. Sound Guard can miss sounds or give false alerts and does not replace a smoke alarm or any safety device.

## How it works

```mermaid
flowchart LR
    A["Phone microphone"] --> B["Web app<br/>(Vercel)"]
    B --> G2["On-device tools<br/>Sound Guard · meter · diary"]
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
2. The server resamples it to 16 kHz.
3. The model classifies the whole clip and each 2-second window.
4. Unclear results are marked **Not sure**.
5. The loudness is estimated and checked against the local zone limit.

## Model training

```mermaid
flowchart LR
    A["UrbanSound8K<br/>8,732 clips"] --> B["16 kHz audio<br/>up to 4 s"]
    B --> C["YAMNet<br/>(pretrained)"]
    C --> D["Mean and max<br/>of embeddings"]
    D --> E["Neural network<br/>classifier"]
    E --> F["10-fold testing"]
    E --> G["One ONNX file"]
```

- **Transfer learning:** [YAMNet](https://www.tensorflow.org/hub/tutorials/yamnet) turns audio into 1,024 values per frame. Their mean and maximum (2,048 values) describe the clip.
- **Classifier:** one dense layer of 512 units with dropout, trained for 20 epochs.
- **Serving:** exported to ONNX and run with ONNX Runtime.
- **Reproduce:** run [the training notebook](backend/UrbanNoiseNet_YAMNet.ipynb) in Google Colab.

The earlier gradient boosting model (73.96%, `train_model.py`) is kept. Set `MODEL=classic` on the server to use it.

In the app, YAMNet's own list of 521 sounds also runs in the browser to show what else was heard and to cross-check the result.

## Model performance

| Metric | Value |
|---|---|
| Mean accuracy (official 10-fold cross-validation) | **78.08%** (± 3.27) |
| Previous model, same test | 73.96% |
| Classes | 10 |

**Strongest:** gun shot (F1 0.95) and siren (0.90). **Weakest:** air conditioner (0.59) and jackhammer (0.64).

<details>
<summary><b>Results for each class</b></summary>

| Class | Precision | Recall | F1 | Clips |
|---|---|---|---|---|
| Air conditioner | 0.63 | 0.56 | 0.59 | 1,000 |
| Car horn | 0.83 | 0.83 | 0.83 | 429 |
| Children playing | 0.87 | 0.87 | 0.87 | 1,000 |
| Dog bark | 0.84 | 0.89 | 0.86 | 1,000 |
| Drilling | 0.71 | 0.84 | 0.77 | 1,000 |
| Engine idling | 0.70 | 0.64 | 0.67 | 1,000 |
| Gun shot | 0.93 | 0.96 | 0.95 | 374 |
| Jackhammer | 0.68 | 0.60 | 0.64 | 1,000 |
| Siren | 0.92 | 0.88 | 0.90 | 929 |
| Street music | 0.79 | 0.88 | 0.84 | 1,000 |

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
![MediaPipe](https://img.shields.io/badge/MediaPipe-on--device_audio-0097A7?style=flat-square)
![PWA](https://img.shields.io/badge/PWA-installable-5A0FC8?style=flat-square&logo=pwa&logoColor=white)

**Hosting**

![Render](https://img.shields.io/badge/Render-backend-46E3B7?style=flat-square&logo=render&logoColor=black)
![Vercel](https://img.shields.io/badge/Vercel-frontend-000000?style=flat-square&logo=vercel&logoColor=white)

| Part | Tool | Used for |
|---|---|---|
| Audio capture | MediaRecorder, Web Audio API | Record clips, draw the spectrum and measure levels |
| On-device sound detection | MediaPipe, YAMNet | Sound Guard and the wider sound list |
| API | FastAPI, Uvicorn | Serve classification and community features |
| Audio processing | librosa, NumPy | Features and A-weighted loudness |
| Model | YAMNet, TensorFlow (training), ONNX Runtime | Classify the sound |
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
│   ├── yamnet.py        # current model
│   ├── features.py      # features for the classic model
│   ├── acoustics.py     # loudness measurement
│   ├── train_model.py   # model training
│   └── test_*.py        # tests
├── docs/screenshots/    # images in this README
├── frontend/
│   ├── assets/          # developer photo
│   ├── icons/           # app icons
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

All 43 tests pass.

## API reference

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/health` | Public | Server and model status |
| POST | `/classify` | Public | Classify a WAV clip (form field `file`) |
| GET | `/map/cells`, `/events` | Public | Community readings |
| DELETE | `/readings/{id}` | Sharer or officer | Remove a reading |
| GET | `/zones`, `/zones/limits` | Public | Zones and limits |
| POST, DELETE | `/zones`, `/zones/{id}` | Officer | Manage zones |
| DELETE | `/readings` | Officer | Remove all readings |
| POST | `/complaints` | Signed in | File a complaint |
| GET | `/complaints/mine` | Signed in | Your complaints |
| GET, PATCH | `/complaints`, `/complaints/{id}` | Officer | Review complaints |
| GET | `/analytics` | Officer | Summary of readings |

## Privacy

- Recorded clips are sent to the server to produce a result and are not stored.
- Sound Guard and the live meter process audio on your phone only.
- The noise diary is kept in your browser on your device.
- Readings are shared only if you opt in, with the location rounded to about 100 m.
- Complaints are saved with your account and the location you provide.

## Troubleshooting

| Problem | What to do |
|---|---|
| **Demo result** appears | The values are random. Allow the microphone, wait a minute, and try again |
| First request is slow | The free server is waking up |
| Level seems wrong | Calibrate with a sound level meter |
| Sound Guard does not load | Check your internet; it downloads the sound model on first use |
| Alerts stop | Keep the Sound Guard screen open |
| Old design still shows | Close the app completely and open it again |

## Roadmap

- [ ] Replace sample data with live data
- [ ] Show an error instead of random demo results
- [ ] Hindi and Bengali language support
- [ ] Add rate limiting to `/classify`
- [ ] Improve accuracy on air conditioner and other weak classes

## Acknowledgments

J. Salamon, C. Jacoby and J. P. Bello, *A Dataset and Taxonomy for Urban Sound Research*, ACM Multimedia 2014.

## Author

<div align="center">

<img src="frontend/assets/developer.jpg" width="160" alt="Sugata Nayak">

### Sugata Nayak

**AI/ML Engineer · Full Stack Developer**<br>
B.Tech CSE (AI), Institute of Engineering & Management, Kolkata

[![GitHub](https://img.shields.io/badge/GitHub-TECH--SUGATA-181717?style=for-the-badge&logo=github)](https://github.com/TECH-SUGATA)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge)](https://linkedin.com/in/sugata-nayak-343099322)
[![Portfolio](https://img.shields.io/badge/Portfolio-Visit-6fd3c0?style=for-the-badge)](https://tech-sugata.github.io/PORTFOLIO/)
[![Email](https://img.shields.io/badge/Email-Write-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:sugatanayak65@gmail.com)

GSSoC 2026 Contributor (AI/Agents) · Google Student Ambassador 2026<br>
Microsoft Certified: Azure AI Apps and Agents Developer · Oracle Certified Foundations Associate

</div>

---

<div align="center">

Released under the [MIT License](LICENSE).<br>
**If you find this project useful, consider giving it a ⭐**

</div>
