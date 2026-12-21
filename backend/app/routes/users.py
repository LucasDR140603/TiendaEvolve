from fastapi import APIRouter,Depends,Header,HTTPException
from sqlalchemy.orm import Session
from app import services
from app.db import get_db
from app.models import User
from app.observability import fingerprint
from app.schemas import LoginIn, UserIn

router=APIRouter(tags=["users"])

def _bearer_token(authorization:str | None)->str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401,"Invalid or expired token")
    return authorization.removeprefix("Bearer ")

def current_user(authorization: str | None=Header(default=None),db:Session=Depends(get_db))->User:
    token=_bearer_token(authorization)
    user=services.get_user_by_session(db,token)
    if user is None:
        raise HTTPException(401,"Invalid or expired token")
    return user

def user_to_dict(user:User)->dict:
    return {
        "id":user.id,
        "email":user.email,
        "full_name":user.full_name,
        "created_at":user.created_at.isoformat()
    }

@router.post("/users",status_code=201)
async def register(body:UserIn,db: Session=Depends(get_db)):
    user=services.register(db,body.email,body.password,body.full_name)
    if user is None:
        raise HTTPException(409,f"Email {body.email} is already registered")
    return user_to_dict(user)

@router.post("/login")
async def login(body: LoginIn, db: Session = Depends(get_db)):
    session = services.login(db, body.email, body.password)
    if session is None:
        raise HTTPException(401, "Invalid email or password")
    return {"token": session.token}

@router.post("/logout", status_code=204)
def logout(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    token = _bearer_token(authorization)
    services.logout(db, token)

@router.get("/me")
def me(user: User = Depends(current_user)):
    return user_to_dict(user)