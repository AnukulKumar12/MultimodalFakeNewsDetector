"""
Utility to generate synthetic visual test assets for Multimodal Fake News Detection.
Creates realistic high-contrast news imagery for instant multimodal testing:
- isro_satellite.jpg (Science / Real)
- himalaya_alien.jpg (Conspiracy / Fake)
- rbi_governor.jpg (Economy / Real)
- miracle_garlic.jpg (Health Misinformation / Fake)
- tech_summit.jpg (Technology / Real)
"""

import os
from PIL import Image, ImageDraw, ImageFont

DATASET_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_IMG_DIR = os.path.join(DATASET_DIR, "sample_images")
os.makedirs(SAMPLE_IMG_DIR, exist_ok=True)

IMAGE_CONFIGS = [
    {
        "filename": "isro_satellite.jpg",
        "bg_color": (15, 23, 42),
        "accent": (56, 189, 248),
        "title": "ISRO SPACE MISSION",
        "sub": "Satellite Orbit Insertion - Satish Dhawan Centre"
    },
    {
        "filename": "himalaya_alien.jpg",
        "bg_color": (30, 27, 75),
        "accent": (239, 68, 68),
        "title": "ALIEN BASE CLAIM",
        "sub": "Unverified Viral Social Media Photo"
    },
    {
        "filename": "rbi_governor.jpg",
        "bg_color": (20, 83, 45),
        "accent": (34, 197, 94),
        "title": "RESERVE BANK OF INDIA",
        "sub": "Official Monetary Policy Committee Briefing"
    },
    {
        "filename": "miracle_garlic.jpg",
        "bg_color": (69, 26, 3),
        "accent": (245, 158, 11),
        "title": "MIRACLE REMEDY ALERT",
        "sub": "WhatsApp Misinformation Forward"
    },
    {
        "filename": "tech_summit.jpg",
        "bg_color": (30, 58, 138),
        "accent": (96, 165, 250),
        "title": "NATIONAL AI SUMMIT",
        "sub": "Bengaluru Innovation & Computing Conclave"
    }
]


def generate_sample_images():
    for cfg in IMAGE_CONFIGS:
        img = Image.new("RGB", (640, 480), color=cfg["bg_color"])
        draw = ImageDraw.Draw(img)

        # Draw tech grid / aesthetic graphics
        for y in range(0, 480, 40):
            draw.line([(0, y), (640, y)], fill=(cfg["bg_color"][0] + 15, cfg["bg_color"][1] + 15, cfg["bg_color"][2] + 25), width=1)
        for x in range(0, 640, 40):
            draw.line([(x, 0), (x, 480)], fill=(cfg["bg_color"][0] + 15, cfg["bg_color"][1] + 15, cfg["bg_color"][2] + 25), width=1)

        # Geometric accent frame
        draw.rectangle([(25, 25), (615, 455)], outline=cfg["accent"], width=3)
        draw.rectangle([(35, 35), (605, 110)], fill=(0, 0, 0, 100), outline=cfg["accent"], width=1)

        # Draw labels
        draw.text((50, 50), cfg["title"], fill=cfg["accent"])
        draw.text((50, 80), cfg["sub"], fill=(220, 225, 235))
        draw.text((50, 420), "Multimodal Fake News Detection Dataset Sample | ResNet-50 Feature Input", fill=(148, 163, 184))

        out_path = os.path.join(SAMPLE_IMG_DIR, cfg["filename"])
        img.save(out_path, quality=90)
        print(f"Generated sample image: {out_path}")


if __name__ == "__main__":
    generate_sample_images()
