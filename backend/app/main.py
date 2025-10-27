# backend/app/main.py
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import timedelta
import json
import logging
from fastapi import Body

from .database import engine, Base, get_db
from . import models, schemas, crud, summarizer, auth

# create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Medical Summarizer API")

# CORS - allow Streamlit local by default, but you can add production origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"msg": "Medical Summarizer backend running"}


# --- Auth Endpoints ---

@app.post("/signup")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_username(db, user.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")
    hashed = auth.hash_password(user.password)
    db_user = crud.create_user(db, user, hashed)
    return {"msg": "user created", "username": db_user.username}


@app.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    try:
        body = await request.json()
    except Exception:
        form = await request.form()
        body = dict(form)

    username = body.get("username")
    password = body.get("password")
    if not username or not password:
        raise HTTPException(status_code=400, detail="username and password required")

    db_user = crud.get_user_by_username(db, username)
    if not db_user or not auth.verify_password(password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = auth.create_access_token(username, expires_delta=timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES))
    return {"access_token": token, "token_type": "bearer"}


# --- Record Endpoints ---

@app.get("/records")
def list_records(username: str = Depends(auth.get_current_username), db: Session = Depends(get_db)):
    try:
        print("DEBUG: username from token =", username)
        db_user = crud.get_user_by_username(db, username)
        print("DEBUG: db_user =", db_user)
        if not db_user:
            raise HTTPException(status_code=404, detail="User not found")
        recs = crud.get_records_by_user(db, db_user.id)
        print("DEBUG: records count =", len(recs))
        out = []
        for r in recs:
            out.append({
                "id": r.id,
                "title": r.title,
                "original_text": r.original_text,
                "summary": r.summary,
                "key_terms": r.key_terms,
                "created_at": r.created_at.isoformat() if r.created_at else None
            })
        return out
    except Exception as e:
        import traceback
        print("ERROR TRACEBACK:", traceback.format_exc())
        logger.exception("Error fetching records")
        raise HTTPException(status_code=500, detail=str(e))  # <-- return real error for now

@app.post("/records")
def create_record(record_in: schemas.RecordCreate, username: str = Depends(auth.get_current_username), db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    try:
        # Summarize and extract key terms
        summary, entities = summarizer.summarize_and_extract(record_in.original_text)
        key_terms_json = json.dumps(entities, ensure_ascii=False)

        # Create record in DB
        new_record = crud.create_record(db, db_user.id, record_in, summary, key_terms_json)

        return {
            "id": new_record.id,
            "title": new_record.title,
            "original_text": new_record.original_text,
            "summary": new_record.summary,
            "key_terms": new_record.key_terms,
            "created_at": new_record.created_at.isoformat() if new_record.created_at else None
        }
    except Exception as e:
        logger.exception("Error creating record")
        raise HTTPException(status_code=500, detail=str(e))
