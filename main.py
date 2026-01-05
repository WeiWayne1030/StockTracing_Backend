from fastapi import FastAPI
from api.watchlist import router as watchlist_router
from api.stocks import router as stocks_router

app = FastAPI(title="Stock Tracker API")

app.include_router(watchlist_router)
app.include_router(stocks_router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to Stock Tracker API",
        "endpoints": [
            "/api/stocks/{symbol}/quote",
            "/api/stocks/{symbol}/history",
            "/api/watchlist"
        ]
    }