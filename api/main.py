import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt
import joblib
import jwt
import pandas as pd
from fastapi import Depends, FastAPI, Header, HTTPException, UploadFile
from pydantic import BaseModel


ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv("PDS_DB_PATH", ROOT / "data" / "pds.db"))
JWT_SECRET = os.getenv("PDS_JWT_SECRET", "change-this-in-production")
MODEL_PATH = ROOT / "models" / "public_website_popularity.joblib"
PROCESSED_PATH = ROOT / "data" / "external" / "processed" / "online_news_popularity_processed.csv"

app = FastAPI(title="SearchPilot PDS API", version="1.0")


class LoginRequest(BaseModel):
    username: str
    password: str


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Admin', 'User / Analyst')),
                active INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                input_json TEXT NOT NULL,
                prediction INTEGER NOT NULL,
                probability REAL NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL
            );
            """
        )

initialize_database()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def ensure_user(username: str, password: str, role: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()
        if row is None:
            connection.execute(
                "INSERT INTO users(username,password_hash,role,active) VALUES(?,?,?,1)",
                (username, hash_password(password), role),
            )


ensure_user(
    os.getenv("PDS_ADMIN_USERNAME", "admin"),
    os.getenv("PDS_ADMIN_PASSWORD", "change-me"),
    "Admin",
)
ensure_user(
    os.getenv("PDS_USER_USERNAME", "analyst"),
    os.getenv("PDS_USER_PASSWORD", "change-me"),
    "User / Analyst",
)


def current_user(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        payload = jwt.decode(
            authorization.split(" ", 1)[1],
            JWT_SECRET,
            algorithms=["HS256"],
        )
        return payload
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def require_admin(user=Depends(current_user)):
    if user.get("role") != "Admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    return user


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/auth/login")
def login(request: LoginRequest):
    with get_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ? AND active = 1",
            (request.username,),
        ).fetchone()
    if not user or not bcrypt.checkpw(
        request.password.encode(), user["password_hash"].encode()
    ):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    payload = {
        "sub": user["username"],
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=8),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer", "role": user["role"]}


@app.get("/models")
def models(user=Depends(current_user)):
    return {
        "models": [
            {
                "name": "public_website_popularity",
                "path": str(MODEL_PATH),
                "active": MODEL_PATH.exists(),
            }
        ]
    }


@app.post("/datasets/upload")
async def upload_dataset(file: UploadFile, user=Depends(require_admin)):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")
    destination = ROOT / "data" / "uploads" / file.filename
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    return {"status": "uploaded", "filename": file.filename, "bytes": len(content)}


@app.post("/predict")
async def predict(file: UploadFile, user=Depends(current_user)):
    frame = pd.read_csv(file.file)
    if not PROCESSED_PATH.exists() or not MODEL_PATH.exists():
        raise HTTPException(status_code=503, detail="Model or dataset unavailable")
    training = pd.read_csv(PROCESSED_PATH)
    feature_names = [column for column in training.columns if column != "high_popularity"]
    missing = [column for column in feature_names if column not in frame.columns]
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing columns: {missing}")
    model = joblib.load(MODEL_PATH)
    selected = frame[feature_names]
    predictions = model.predict(selected).tolist()
    probabilities = model.predict_proba(selected)[:, 1].tolist()
    with get_connection() as connection:
        for index, (prediction, probability) in enumerate(zip(predictions, probabilities)):
            connection.execute(
                "INSERT INTO predictions(username,input_json,prediction,probability,created_at)"
                " VALUES(?,?,?,?,?)",
                (
                    user["sub"],
                    frame.iloc[index].to_json(),
                    int(prediction),
                    float(probability),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
    return {
        "predictions": predictions,
        "probabilities": probabilities,
        "username": user["sub"],
    }
