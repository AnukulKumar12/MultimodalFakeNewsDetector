"""
Database module for Multimodal Fake News Detection System.
Implements the exact ER Schema documented in Project Report Chapter 4 (Pages 44-45):
- User (user_id, name, email, password_hash, created_at)
- News (news_id, user_id, title, news_text, image_path, submission_date)
- Prediction / Analysis (prediction_id, news_id, model_type, predicted_label, confidence_score, details, prediction_date)
- Image (image_id, news_id, file_path, filename, content_type, uploaded_at)
"""

import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "fakenews_system.db")
SQLALCHEMY_DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DB_PATH}")

# SQLite connection args
connect_args = {"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    news_items = relationship("News", back_populates="user", cascade="all, delete-orphan")


class News(Base):
    __tablename__ = "news"

    news_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    title = Column(String(255), nullable=True)
    news_text = Column(Text, nullable=False)
    image_path = Column(String(500), nullable=True)
    submission_date = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="news_items")
    predictions = relationship("Prediction", back_populates="news", cascade="all, delete-orphan")
    images = relationship("ImageRecord", back_populates="news", cascade="all, delete-orphan")


class Prediction(Base):
    __tablename__ = "predictions"

    prediction_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    news_id = Column(Integer, ForeignKey("news.news_id"), nullable=False)
    model_type = Column(String(50), nullable=False)  # "Text Only (RoBERTa)" or "Text + Image (RoBERTa+ResNet50)"
    predicted_label = Column(String(20), nullable=False)  # "REAL" or "FAKE"
    confidence_score = Column(Float, nullable=False)  # e.g., 92.3
    text_model = Column(String(50), default="RoBERTa")
    image_model = Column(String(50), default="ResNet50")
    classifier_type = Column(String(50), default="Multimodal Fusion")
    details_json = Column(Text, nullable=True)
    prediction_date = Column(DateTime, default=datetime.utcnow)

    # Relationship
    news = relationship("News", back_populates="predictions")


class ImageRecord(Base):
    __tablename__ = "images"

    image_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    news_id = Column(Integer, ForeignKey("news.news_id"), nullable=False)
    file_path = Column(String(500), nullable=False)
    filename = Column(String(255), nullable=False)
    content_type = Column(String(100), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    news = relationship("News", back_populates="images")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
