from fastapi import APIRouter, HTTPException, Query
from services.market_data import get_stock_history, get_stock_quote

router = APIRouter(
    prefix="/api/stocks",
    tags=["Stocks"]
)

@router.get("/{symbol}/history")
async def stock_history(symbol: str, period: str = "1mo", interval: str = "1d"):
    data = await get_stock_history(symbol, period, interval)

    if data is None:
        raise HTTPException(status_code=502, detail="Market data provider error (likely network or SSL issue)")

    if not data:
        raise HTTPException(status_code=404, detail=f"No history data found for {symbol}")

    return data

@router.get("/{symbol}/quote")
async def stock_quote(symbol: str):
    data = await get_stock_quote(symbol)
    if not data:
        raise HTTPException(status_code=404, detail=f"Stock quote for {symbol} not found")
    return data

@router.get("/{symbol}")
async def stock_info(symbol: str):
    """Alias for /quote to be more flexible"""
    return await stock_quote(symbol)
