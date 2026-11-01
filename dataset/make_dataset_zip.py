"""
Creates a distributable zip archive 'dataset_and_database.zip'
containing the multimodal dataset CSV, benchmark guide, and sample test images.
"""

import os
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
ZIP_OUT = os.path.join(BASE_DIR, "dataset_and_database.zip")


def create_zip():
    print(f"Creating zip package: {ZIP_OUT}")
    with zipfile.ZipFile(ZIP_OUT, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(DATASET_DIR):
            for file in files:
                if file.endswith(".zip"):
                    continue
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, BASE_DIR)
                zipf.write(file_path, arcname=rel_path)
                print(f"  Added: {rel_path}")

        # Also add database if present
        db_file = os.path.join(BASE_DIR, "fakenews_system.db")
        if os.path.exists(db_file):
            zipf.write(db_file, arcname="fakenews_system.db")
            print("  Added: fakenews_system.db")

    print(f"\nSuccessfully generated {ZIP_OUT} ({round(os.path.getsize(ZIP_OUT)/1024, 2)} KB)")


if __name__ == "__main__":
    create_zip()
