from pathlib import Path
import os

REPOSITORY_ROOT=Path(__file__).resolve().parents[2]
IMAGES_DIR=Path(os.environ.get("IMAGES_DIR",REPOSITORY_ROOT / "data" / "images"))