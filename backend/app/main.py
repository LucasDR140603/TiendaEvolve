from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.observability import configure_logging,log,log_requests
from app.routes import products,cart,orders,categories,users
from app.config import CORS_ORIGIN, IMAGES_DIR
configure_logging()
app:FastAPI=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGIN,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.middleware("http")(log_requests)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(categories.router)
app.include_router(users.router)
@app.get("/health")
def health():
    return {"status": "ok"}
@app.get('/')
async def get():
    log.info("backend running")
    return 'Backend running'
app.mount("/images",StaticFiles(directory=IMAGES_DIR),name="images")