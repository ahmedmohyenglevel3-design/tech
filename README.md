Luxora Backend Deployment Instructions...

1. Backend on Render:
   - Add DATABASE_URL and SECRET_KEY.
   - Start command: gunicorn backend.manage:app --bind 0.0.0.0:$PORT

2. Local:
   - pip install -r requirements.txt
   - python backend/app.py
