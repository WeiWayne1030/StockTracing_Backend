from pydantic import BaseModel

class WatchlistCreate(BaseModel):
    symbol: str
    name: str

class WatchlistUpdate(BaseModel):
    symbol: str | None = None
    name: str | None = None

class WatchlistResponse(BaseModel):
    id: int
    symbol: str
    name: str

    class Config:
        orm_mode = True