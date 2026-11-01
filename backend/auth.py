"""
Authentication and security helpers for Multimodal Fake News Detection System.
Provides secure password hashing, JWT / signed token generation, and user validation.
Fully self-contained: works with python-jose if installed, with seamless built-in fallback.
"""

import os
import json
import base64
import hashlib
import hmac
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from backend.database import get_db, User

try:
    from jose import JWTError, jwt
    JOSE_AVAILABLE = True
except ImportError:
    JOSE_AVAILABLE = False

SECRET_KEY = os.environ.get("JWT_SECRET", "fake-news-multimodal-secret-key-2026-roberta-resnet")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token", auto_error=False)


def hash_password(password: str) -> str:
    """Hash password using salt + SHA-256 (reliable across all Windows environments)."""
    salt = "multimodal_salt_pit_2026"
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify plain password against hashed password."""
    return hmac.compare_digest(hash_password(plain_password), hashed_password)


def _custom_sign_token(payload: Dict[str, Any]) -> str:
    """Fallback secure signed token generator if python-jose is not installed."""
    data_str = json.dumps(payload, sort_keys=True)
    b64_data = base64.urlsafe_b64encode(data_str.encode("utf-8")).decode("utf-8")
    sig = hmac.new(SECRET_KEY.encode("utf-8"), b64_data.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{b64_data}.{sig}"


def _custom_verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Fallback secure signed token verifier."""
    try:
        parts = token.split(".")
        if len(parts) != 2:
            return None
        b64_data, sig = parts
        expected_sig = hmac.new(SECRET_KEY.encode("utf-8"), b64_data.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected_sig):
            return None
        data_str = base64.urlsafe_b64decode(b64_data.encode("utf-8")).decode("utf-8")
        payload = json.loads(data_str)
        # Check expiration
        exp = payload.get("exp")
        if exp and datetime.utcfromtimestamp(exp) < datetime.utcnow():
            return None
        return payload
    except Exception:
        return None


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": int(expire.timestamp())})

    if JOSE_AVAILABLE:
        try:
            return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        except Exception:
            return _custom_sign_token(to_encode)
    return _custom_sign_token(to_encode)


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    if JOSE_AVAILABLE:
        try:
            return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        except Exception:
            return _custom_verify_token(token)
    return _custom_verify_token(token)


def get_current_user_optional(token: Optional[str] = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Optional[User]:
    """Retrieve user if token present, otherwise None (allows guest analysis)."""
    if not token:
        return None
    payload = decode_token(token)
    if not payload:
        return None
    user_id = payload.get("sub")
    if user_id is None:
        return None

    try:
        user = db.query(User).filter(User.user_id == int(user_id)).first()
        return user
    except Exception:
        return None


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Require authenticated user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exception
    payload = decode_token(token)
    if not payload:
        raise credentials_exception
    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    user = db.query(User).filter(User.user_id == int(user_id)).first()
    if user is None:
        raise credentials_exception
    return user
