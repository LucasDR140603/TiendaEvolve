from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()
REPOSITORY_ROOT=Path(__file__).resolve().parents[2]
IMAGES_DIR=Path(os.environ.get("IMAGES_DIR",REPOSITORY_ROOT / "data" / "images"))

CORS_ORIGINS=[*[
    origin.strip().rstrip("/")
    for origin in os.environ.get("CORS_ORIGIN","http://localhost:5173").split(",")
    if origin.strip()
],'http://localhost:5174']

PLACEHOLDER_CUSTOMER_EMAIL="customer@evolve-shop.example"
PUBLIC_WEB_URL = os.environ.get("PUBLIC_WEB_URL", CORS_ORIGINS[0] if CORS_ORIGINS else "http://localhost:5173").rstrip("/")
STRIPE_SECRET_KEY=os.environ["STRIPE_SECRET_KEY"]