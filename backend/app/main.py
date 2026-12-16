from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.observability import configure_logging,log,log_requests
from app.routes import products,cart
from app.config import IMAGES_DIR
configure_logging()
app:FastAPI=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173","http://localhost:5174"],
    allow_methods=["*"],
    allow_headers=["*"]
)
app.middleware("http")(log_requests)
app.include_router(products.router)
app.include_router(cart.router)
@app.get("/health")
def health():
    return {"status": "ok"}
@app.get('/')
async def get():
    return 'Backend running'

app.mount("/images",StaticFiles(directory=IMAGES_DIR),name="images")