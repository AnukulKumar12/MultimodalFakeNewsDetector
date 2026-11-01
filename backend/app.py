"""
FastAPI Main Application for Multimodal Fake News Detection System.
Provides REST endpoints for:
- User Authentication (Signup / Login / Session)
- News Analysis (RoBERTa Text-Only & RoBERTa + ResNet-50 Multimodal Fusion)
- Prediction History & Database Storage
- Recent Indian News Feed with instant verification
- Serves Frontend Static Files
"""

import os
import json
import shutil
import uuid
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import init_db, get_db, User, News, Prediction, ImageRecord
from backend.auth import (
    hash_password, verify_password, create_access_token,
    get_current_user, get_current_user_optional
)
from backend.models.predictor import predictor_instance
from backend.news_service import get_recent_india_news

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(FRONTEND_DIR, exist_ok=True)
os.makedirs(os.path.join(FRONTEND_DIR, "css"), exist_ok=True)
os.makedirs(os.path.join(FRONTEND_DIR, "js"), exist_ok=True)

# Copy generated Himalayan alien image to uploads for direct access
gen_alien_src = r"C:\Users\lokes\.gemini\antigravity\brain\046d0ac6-e94a-4ea0-9580-f03025dc07ee\himalayan_alien_base_1791382872158.jpg"
if os.path.exists(gen_alien_src):
    try:
        shutil.copy2(gen_alien_src, os.path.join(UPLOAD_DIR, "himalayan_alien.jpg"))
        dataset_img_dir = os.path.join(BASE_DIR, "dataset", "sample_images")
        os.makedirs(dataset_img_dir, exist_ok=True)
        shutil.copy2(gen_alien_src, os.path.join(dataset_img_dir, "himalayan_alien.jpg"))
    except Exception as e:
        pass

# Initialize database schema
init_db()

app = FastAPI(
    title="Multimodal Fake News Detection System",
    description="Research-grade Text + Image Fake News Detection using RoBERTa & ResNet-50 (Parul University 2026-27)",
    version="1.0.0"
)

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic Schemas (Using standard str to avoid extra email-validator package dependency)
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


# ------------------ AUTHENTICATION ENDPOINTS ------------------ #

@app.post("/api/auth/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if "@" not in req.email or "." not in req.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a valid email address."
        )
    existing = db.query(User).filter(User.email == req.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists."
        )
    if len(req.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters."
        )

    user = User(
        name=req.name.strip(),
        email=req.email.lower().strip(),
        password_hash=hash_password(req.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.user_id), "email": user.email})
    return {
        "success": True,
        "message": "User registered successfully",
        "token": token,
        "user": {
            "user_id": user.user_id,
            "name": user.name,
            "email": user.email
        }
    }


@app.post("/api/auth/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email.lower()).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    token = create_access_token({"sub": str(user.user_id), "email": user.email})
    return {
        "success": True,
        "message": "Login successful",
        "token": token,
        "user": {
            "user_id": user.user_id,
            "name": user.name,
            "email": user.email
        }
    }


@app.get("/api/auth/me")
def get_user_profile(user: User = Depends(get_current_user)):
    return {
        "user_id": user.user_id,
        "name": user.name,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }


# ------------------ PREDICTION ENDPOINTS ------------------ #

@app.post("/api/predict")
async def analyze_news(
    news_text: str = Form(...),
    title: Optional[str] = Form(None),
    detection_mode: str = Form("auto"),  # "text_only", "multimodal", or "auto"
    image_file: Optional[UploadFile] = File(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Main Detection Endpoint (Implements Algorithms 1, 2, and 3 from Report Pages 49-53).
    Executes:
    - RoBERTa text feature extraction
    - ResNet50 visual feature extraction (if image provided)
    - Multimodal Feature Fusion
    - Returns prediction (Real or Fake) and stores in database.
    """
    text = news_text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="News text cannot be empty.")

    image_bytes = None
    saved_image_relative_path = None
    image_filename = None

    if image_file and image_file.filename:
        image_bytes = await image_file.read()
        if len(image_bytes) > 0:
            ext = os.path.splitext(image_file.filename)[1] or ".jpg"
            unique_name = f"{uuid.uuid4().hex}{ext}"
            disk_path = os.path.join(UPLOAD_DIR, unique_name)
            with open(disk_path, "wb") as f:
                f.write(image_bytes)
            saved_image_relative_path = f"/uploads/{unique_name}"
            image_filename = image_file.filename

    # Execute Deep Learning Model Prediction
    result = predictor_instance.predict(
        text=text,
        image_bytes=image_bytes,
        mode=detection_mode
    )

    # Store in database according to ER Diagram (Pages 44-45)
    news_record = News(
        user_id=current_user.user_id if current_user else None,
        title=title or (text[:60] + "..." if len(text) > 60 else text),
        news_text=text,
        image_path=saved_image_relative_path
    )
    db.add(news_record)
    db.flush()

    if saved_image_relative_path and image_filename:
        img_record = ImageRecord(
            news_id=news_record.news_id,
            file_path=saved_image_relative_path,
            filename=image_filename,
            content_type=image_file.content_type if image_file else "image/jpeg"
        )
        db.add(img_record)

    pred_record = Prediction(
        news_id=news_record.news_id,
        model_type=result["detection_mode"],
        predicted_label=result["prediction"],
        confidence_score=result["confidence_score"],
        text_model=result["text_model"],
        image_model=result["image_model"],
        classifier_type=result["classifier"],
        details_json=json.dumps(result.get("analysis_reasons", []))
    )
    db.add(pred_record)
    db.commit()

    return {
        "status": "success",
        "prediction_id": pred_record.prediction_id,
        "news_id": news_record.news_id,
        "result": result,
        "image_url": saved_image_relative_path
    }


# ------------------ HISTORY ENDPOINTS ------------------ #

@app.get("/api/history")
def get_prediction_history(
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """Fetches user prediction history (or system recent history for guests)."""
    query = db.query(Prediction, News).join(News, Prediction.news_id == News.news_id)
    if current_user:
        query = query.filter(News.user_id == current_user.user_id)
    
    records = query.order_by(Prediction.prediction_date.desc()).limit(20).all()

    history_items = []
    for pred, news in records:
        reasons = []
        if pred.details_json:
            try:
                reasons = json.loads(pred.details_json)
            except Exception:
                pass
        history_items.append({
            "prediction_id": pred.prediction_id,
            "news_id": news.news_id,
            "title": news.title,
            "news_text": news.news_text,
            "image_url": news.image_path,
            "predicted_label": pred.predicted_label,
            "confidence_score": pred.confidence_score,
            "model_type": pred.model_type,
            "text_model": pred.text_model,
            "image_model": pred.image_model,
            "reasons": reasons,
            "date": pred.prediction_date.strftime("%Y-%m-%d %H:%M")
        })

    return {"history": history_items}


@app.delete("/api/history/{prediction_id}")
def delete_history_item(
    prediction_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    pred = db.query(Prediction).filter(Prediction.prediction_id == prediction_id).first()
    if not pred:
        raise HTTPException(status_code=404, detail="Prediction record not found")
    
    news = db.query(News).filter(News.news_id == pred.news_id).first()
    if news:
        db.delete(news)
    db.delete(pred)
    db.commit()
    return {"status": "success", "message": "Record deleted"}


# ------------------ RECENT INDIA NEWS FEED ------------------ #

@app.get("/api/news/india")
def get_india_news():
    """Returns recent trending Indian news items with verification capability."""
    return {"articles": get_recent_india_news()}


# ------------------ SYSTEM HEALTH / STATUS ------------------ #

@app.get("/api/health")
def health_check():
    import platform
    return {
        "status": "online",
        "system": "Multimodal Fake News Detection System",
        "institution": "Parul Institute of Technology (2026-27)",
        "models": {
            "text": "RoBERTa (roberta-base)",
            "vision": "ResNet-50",
            "fusion": "Attention-Gated Latent Fusion"
        },
        "python_version": platform.python_version(),
        "device": predictor_instance.device
    }


# Serve uploads and static frontend assets
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")


@app.get("/")
def serve_index():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found. Please create index.html in frontend folder."}
