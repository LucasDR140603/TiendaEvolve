from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()
REPOSITORY_ROOT=Path(__file__).resolve().parents[2]
IMAGES_DIR=Path(os.environ.get("IMAGES_DIR",REPOSITORY_ROOT / "data" / "images"))

CORS_ORIGIN=[*[
    origin.strip().rstrip("/")
    for origin in os.environ.get("CORS_ORIGIN","http://localhost:5173").split(",")
    if origin.strip()
],'http://localhost:5174']

PLACEHOLDER_CUSTOMER_EMAIL="customer@evolve-shop.example"