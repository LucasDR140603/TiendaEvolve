import os
from typing import Annotated
from dotenv import load_dotenv
from sqlalchemy import create_engine
from app.models import Base
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session,sessionmaker
from collections.abc import Generator

load_dotenv()

engine=create_engine(
    os.environ['DATABASE_URL'],
    pool_pre_ping=True
)

SessionLocal=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False)

def get_db()->Generator[Session,None,None]:
    with SessionLocal() as session:
        yield session

SessionDep=Annotated[Session,Depends(get_db)]