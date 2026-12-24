# UrbanNoiseNet

Record a short clip on your phone and find out what is making the noise and how loud it is.

- `backend/` - FastAPI server and sound classification model
- `frontend/` - web app (plain HTML and JavaScript, installable on a phone)

## Run locally

Backend:

    cd backend
    pip install -r requirements.txt
    uvicorn main:app --reload

Frontend: in `frontend/index.html`, set `window.URBANNOISENET_API` to `http://localhost:8000`, then:

    cd frontend
    python -m http.server 5500

Open http://localhost:5500

## Deploy

- Render (backend): Root Directory `backend`
- Vercel (frontend): Root Directory `frontend`

Server settings: `TURSO_DATABASE_URL`, `TURSO_AUTH_TOKEN`, `JWT_SECRET`, `OFFICER_CODE`, `FIREBASE_PROJECT_ID`
