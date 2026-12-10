from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session

from app.db.session import get_session

router = APIRouter()


@router.get("/healthz")
def check_health():
    return {"status": "ok"}


@router.get("/readyz")
def check_readiness(session: Session = Depends(get_session)):
    try:
        session.exec(text("SELECT 1")).scalar_one()
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database Unavailable")

    return {"status": "ok", "database": "ok"}
