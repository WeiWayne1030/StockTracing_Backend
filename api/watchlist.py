from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.database import SessionLocal, engine
from models.watchlist import Watchlist
from api.schemas import (
    WatchlistCreate,
    WatchlistUpdate,
    WatchlistResponse
)

router = APIRouter(
    prefix="/api/watchlist",
    tags=["Watchlist"]
)

# 建立資料表
Watchlist.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=WatchlistResponse)
def create_watchlist(
    item: WatchlistCreate,
    db: Session = Depends(get_db)
):
    watch = Watchlist(**item.dict())
    db.add(watch)
    db.commit()
    db.refresh(watch)
    return watch

@router.get("", response_model=list[WatchlistResponse])
def get_watchlist(db: Session = Depends(get_db)):
    return db.query(Watchlist).all()

@router.put("/{item_id}", response_model=WatchlistResponse)
def update_watchlist(
    item_id: int,
    item: WatchlistUpdate,
    db: Session = Depends(get_db)
):
    watch = db.query(Watchlist).filter(Watchlist.id == item_id).first()
    if not watch:
        raise HTTPException(status_code=404, detail="Not found")

    for key, value in item.dict(exclude_unset=True).items():
        setattr(watch, key, value)

    db.commit()
    db.refresh(watch)
    return watch

@router.delete("/{item_id}")
def delete_watchlist(
    item_id: int,
    db: Session = Depends(get_db)
):
    watch = db.query(Watchlist).filter(Watchlist.id == item_id).first()
    if not watch:
        raise HTTPException(status_code=404, detail="Not found")

    db.delete(watch)
    db.commit()
    return {"message": "Deleted"}