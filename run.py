"""
Single-command Launcher for Multimodal Fake News Detection System.
Initializes the database, generates test sample assets, launches FastAPI server,
and opens the interactive user interface in your default browser.

Usage:
  python run.py
"""

import os
import sys
import webbrowser
import threading
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)


def setup_environment():
    print("=" * 70)
    print("  MULTIMODAL FAKE NEWS DETECTION SYSTEM (PARUL UNIVERSITY 2026-27)")
    print("  Models: RoBERTa (Text) + ResNet-50 (Vision) Feature Fusion")
    print("=" * 70)

    # Ensure uploads and dataset directories
    uploads_dir = os.path.join(BASE_DIR, "uploads")
    os.makedirs(uploads_dir, exist_ok=True)

    # Initialize Database Schema
    print("[1/3] Initializing SQLite / MySQL Database Schema...")
    from backend.database import init_db
    init_db()
    print("      -> Database initialized (fakenews_system.db)")

    # Generate sample images if needed
    print("[2/3] Checking Sample Test Images & Assets...")
    try:
        from dataset.create_sample_images import generate_sample_images
        generate_sample_images()
    except Exception as e:
        print(f"      -> Asset generation note: {e}")

    # Copy sample images to uploads for quick testing in UI
    sample_img_dir = os.path.join(BASE_DIR, "dataset", "sample_images")
    if os.path.exists(sample_img_dir):
        import shutil
        for fn in os.listdir(sample_img_dir):
            src = os.path.join(sample_img_dir, fn)
            dst = os.path.join(uploads_dir, fn)
            if not os.path.exists(dst) and os.path.isfile(src):
                shutil.copy2(src, dst)
        # Also copy aliases for demo
        isro_src = os.path.join(sample_img_dir, "isro_satellite.jpg")
        alien_src = os.path.join(sample_img_dir, "himalaya_alien.jpg")
        if os.path.exists(isro_src):
            shutil.copy2(isro_src, os.path.join(uploads_dir, "sample_isro.jpg"))
        if os.path.exists(alien_src):
            shutil.copy2(alien_src, os.path.join(uploads_dir, "sample_alien.jpg"))

    print("[3/3] Launching FastAPI Web Application on http://127.0.0.1:8000 ...")


def open_browser():
    time.sleep(1.5)
    url = "http://127.0.0.1:8000"
    print(f"\n[+] Opening web interface: {url}")
    webbrowser.open(url)


if __name__ == "__main__":
    setup_environment()

    # Launch browser in a background thread
    threading.Thread(target=open_browser, daemon=True).start()

    # Start Uvicorn server
    try:
        import uvicorn
        uvicorn.run("backend.app:app", host="127.0.0.1", port=8000, reload=True)
    except ImportError:
        print("\nERROR: Uvicorn not installed. Please run: pip install -r requirements.txt")
