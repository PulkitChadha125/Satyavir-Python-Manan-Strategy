"""
mt5_integration.py

Lightweight, reusable helpers to work with MetaTrader 5 via the `MetaTrader5` Python package.

Notes:
- Requires Windows with the MetaTrader 5 desktop terminal installed and logged in at least once.
- Run your script with the same bitness as MT5 (usually 64-bit Python).
- Always call `login_to_mt5()` before other functions in this module.

Author: (Pulkit Chadhas)
"""

from __future__ import annotations

from typing import Dict, List, Any
import MetaTrader5 as mt5


class MT5Error(RuntimeError):
    """Raised for MT5-related operational failures."""


def _ensure_initialized() -> None:
    """
    Ensure the MT5 terminal API is initialized.
    If not initialized, try initializing without credentials (for already-open terminals).
    """
    if mt5.initialize():
        return
    # If already initialized, mt5.initialize() returns True and we return above.
    # If initialization failed here, raise a helpful error.
    raise MT5Error("Failed to initialize MT5 API. Ensure MetaTrader 5 terminal is installed and accessible.")

def connect_mt5():
    if not mt5.initialize():
        print("❌ Failed to connect to MT5:", mt5.last_error())
        return False
    print("✅ Connected to MT5")
    # Display account info
    account_info = mt5.account_info()
    if account_info is not None:
        print(f"✅ Connected to MT5 - Account Number: {account_info.login}")
    return True


def get_symbol_data(symbol: str) -> Dict[str, float]:
    """
    Get current best bid/ask and last traded price for a symbol.

    Args:
        symbol: e.g., 'EURUSD', 'XAUUSD', or broker-specific symbol like 'US500'.

    Returns:
        Dict with keys: {'symbol', 'bid', 'ask', 'ltp'}

    Raises:
        MT5Error: If MT5 is not initialized, symbol is invalid, or data unavailable.
        ValueError: If symbol is missing/invalid.
    """
    if not symbol or not isinstance(symbol, str):
        raise ValueError("`symbol` must be a non-empty string.")

    _ensure_initialized()

    # Make sure the symbol is visible/selected in the Market Watch
    if not mt5.symbol_select(symbol, True):
        code, details = mt5.last_error()
        raise MT5Error(f"Failed to select symbol '{symbol}' (code={code}): {details}")

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        code, details = mt5.last_error()
        raise MT5Error(f"No tick data for '{symbol}' (code={code}): {details}")

    # `tick` is a namedtuple with fields like bid, ask, last
    return {
        "symbol": symbol,
        "bid": float(getattr(tick, "bid", float("nan"))),
        "ask": float(getattr(tick, "ask", float("nan"))),
        "ltp": float(getattr(tick, "last", float("nan"))),
    }


def get_open_positions() -> List[Dict[str, Any]]:
    """
    Fetch all currently open positions.

    Returns:
        A list of dictionaries (one per position). Empty list if none.

    Raises:
        MT5Error: If MT5 is not initialized or positions cannot be retrieved.
    """
    _ensure_initialized()

    positions = mt5.positions_get()
    if positions is None:
        code, details = mt5.last_error()
        raise MT5Error(f"positions_get() failed (code={code}): {details}")

    # Convert MT5 TradePosition objects (namedtuples) to dicts
    result: List[Dict[str, Any]] = []
    for p in positions:
        # The _asdict() method is available on MT5 namedtuples
        try:
            result.append(p._asdict())  # type: ignore[attr-defined]
        except AttributeError:
            # Fallback: build a minimal dict manually
            result.append(
                {
                    "ticket": getattr(p, "ticket", None),
                    "symbol": getattr(p, "symbol", None),
                    "volume": getattr(p, "volume", None),
                    "type": getattr(p, "type", None),  # 0=buy, 1=sell
                    "price_open": getattr(p, "price_open", None),
                    "price_current": getattr(p, "price_current", None),
                    "profit": getattr(p, "profit", None),
                    "comment": getattr(p, "comment", None),
                }
            )
    return result


def get_position_details(ticket_id: int) -> Dict[str, Any]:
    """
    Fetch details for a single open position by its ticket ID.

    Args:
        ticket_id: The position ticket to query.

    Returns:
        A dictionary of position fields.

    Raises:
        ValueError: If ticket_id is invalid.
        MT5Error: If MT5 is not initialized or the position cannot be retrieved.
    """
    if not isinstance(ticket_id, int):
        raise ValueError("`ticket_id` must be an int.")

    _ensure_initialized()

    positions = mt5.positions_get(ticket=ticket_id)
    if positions is None:
        code, details = mt5.last_error()
        raise MT5Error(f"positions_get(ticket={ticket_id}) failed (code={code}): {details}")
    if len(positions) == 0:
        raise MT5Error(f"No open position found with ticket {ticket_id}.")

    pos = positions[0]
    try:
        return pos._asdict()  # type: ignore[attr-defined]
    except AttributeError:
        return {
            "ticket": getattr(pos, "ticket", None),
            "symbol": getattr(pos, "symbol", None),
            "volume": getattr(pos, "volume", None),
            "type": getattr(pos, "type", None),
            "price_open": getattr(pos, "price_open", None),
            "price_current": getattr(pos, "price_current", None),
            "profit": getattr(pos, "profit", None),
            "comment": getattr(pos, "comment", None),
        }


def place_market_order(symbol: str, side: str, volume: float, deviation: int = 20, magic: int = 1000, comment: str = "Open via API") -> int:
    """
    Place a market BUY or SELL order for a symbol and return the order ticket id.

    Args:
        symbol: Trading symbol, e.g., 'EURUSD'.
        side: 'buy' or 'sell' (case-insensitive).
        volume: Trade volume (lots).
        deviation: Max price deviation in points for market execution.
        magic: Magic number for identification.
        comment: Deal comment.

    Returns:
        The order ticket id as an int.

    Raises:
        ValueError: If arguments are invalid.
        MT5Error: If initialization, symbol selection, or order placement fails.
    """
    if not symbol or not isinstance(symbol, str):
        raise ValueError("`symbol` must be a non-empty string.")
    if not isinstance(side, str) or side.lower() not in {"buy", "sell"}:
        raise ValueError("`side` must be 'buy' or 'sell'.")
    if not isinstance(volume, (int, float)) or volume <= 0:
        raise ValueError("`volume` must be a positive number (lots).")

    _ensure_initialized()

    # Ensure symbol selected
    if not mt5.symbol_select(symbol, True):
        code, details = mt5.last_error()
        raise MT5Error(f"Failed to select symbol '{symbol}' (code={code}): {details}")

    # Get symbol info to check filling modes
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        code, details = mt5.last_error()
        raise MT5Error(f"symbol_info('{symbol}') failed (code={code}): {details}")

    # Determine appropriate filling mode
    filling_mode = mt5.ORDER_FILLING_FOK  # Default to FOK
    if symbol_info.filling_mode & 1:  # SYMBOL_FILLING_FOK
        filling_mode = mt5.ORDER_FILLING_FOK
    elif symbol_info.filling_mode & 2:  # SYMBOL_FILLING_IOC
        filling_mode = mt5.ORDER_FILLING_IOC
    elif symbol_info.filling_mode & 4:  # SYMBOL_FILLING_RETURN
        filling_mode = mt5.ORDER_FILLING_RETURN

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        code, details = mt5.last_error()
        raise MT5Error(f"symbol_info_tick('{symbol}') failed (code={code}): {details}")

    side_lower = side.lower()
    if side_lower == "buy":
        order_type = mt5.ORDER_TYPE_BUY
        price = float(getattr(tick, "ask", float("nan")))
    if side_lower == "sell":
        order_type = mt5.ORDER_TYPE_SELL
        price = float(getattr(tick, "bid", float("nan")))

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "price": price,
        "deviation": int(deviation),
        "magic": int(magic),
        "comment": comment,
        "type_filling": filling_mode,
    }

    result = mt5.order_send(request)
    if result is None:
        code, details = mt5.last_error()
        raise MT5Error(f"order_send() returned None (code={code}): {details}")

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        raise MT5Error(f"Order failed: retcode={result.retcode}, comment={getattr(result, 'comment', '')}")

    # Return the order ticket id (may be 0 for pure market deals on some brokers)
    return int(getattr(result, "order", 0))


def close_order(ticket_id: int, deviation: int = 20, magic: int = 1000, comment: str = "Close via API") -> Dict[str, Any]:
    """
    Close an open position by ticket. This sends an opposite market deal.

    Args:
        ticket_id: The position ticket to close.
        deviation: Max price deviation in points for market execution.
        magic: Magic number for identification.
        comment: Deal comment.

    Returns:
        A dictionary with the trade result (retcode, order, deal, etc.) if successful.

    Raises:
        ValueError: If ticket_id is invalid.
        MT5Error: If position not found or the close operation fails.
    """
    if not isinstance(ticket_id, int):
        raise ValueError("`ticket_id` must be an int.")

    _ensure_initialized()

    # Fetch the position by ticket
    position = mt5.positions_get(ticket=ticket_id)
    if position is None:
        code, details = mt5.last_error()
        raise MT5Error(f"positions_get(ticket={ticket_id}) failed (code={code}): {details}")
    if len(position) == 0:
        raise MT5Error(f"No open position found with ticket {ticket_id}.")

    pos = position[0]
    symbol = pos.symbol
    volume = float(pos.volume)
    pos_type = pos.type  # 0=buy (long), 1=sell (short)

    # Ensure symbol selected
    if not mt5.symbol_select(symbol, True):
        code, details = mt5.last_error()
        raise MT5Error(f"Failed to select symbol '{symbol}' before closing (code={code}): {details}")

    # Get symbol info to check filling modes
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        code, details = mt5.last_error()
        raise MT5Error(f"symbol_info('{symbol}') failed (code={code}): {details}")

    # Determine appropriate filling mode
    filling_mode = mt5.ORDER_FILLING_FOK  # Default to FOK
    if symbol_info.filling_mode & 1:  # SYMBOL_FILLING_FOK
        filling_mode = mt5.ORDER_FILLING_FOK
    elif symbol_info.filling_mode & 2:  # SYMBOL_FILLING_IOC
        filling_mode = mt5.ORDER_FILLING_IOC
    elif symbol_info.filling_mode & 4:  # SYMBOL_FILLING_RETURN
        filling_mode = mt5.ORDER_FILLING_RETURN

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        code, details = mt5.last_error()
        raise MT5Error(f"symbol_info_tick('{symbol}') failed (code={code}): {details}")

    # Determine order side and price to close the position
    if pos_type == mt5.POSITION_TYPE_BUY:
        order_type = mt5.ORDER_TYPE_SELL
        price = float(tick.bid)
    else:
        order_type = mt5.ORDER_TYPE_BUY
        price = float(tick.ask)

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": order_type,
        "position": ticket_id,
        "price": price,
        "deviation": deviation,
        "magic": magic,
        "comment": comment,
        "type_filling": filling_mode,
    }

    result = mt5.order_send(request)
    if result is None:
        code, details = mt5.last_error()
        raise MT5Error(f"order_send() returned None (code={code}): {details}")

    # result is a TradeResult; check retcode
    # DONE/PLACED etc. indicate success depending on broker settings
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        raise MT5Error(f"Close failed: retcode={result.retcode}, comment={getattr(result, 'comment', '')}")

    # Return a friendly dict
    try:
        return result._asdict()  # type: ignore[attr-defined]
    except AttributeError:
        return {
            "retcode": getattr(result, "retcode", None),
            "order": getattr(result, "order", None),
            "deal": getattr(result, "deal", None),
            "price": getattr(result, "price", None),
            "comment": getattr(result, "comment", None),
            "request_id": getattr(result, "request_id", None),
        }


# if __name__ == "__main__":
#     # Minimal smoke test (edit with real credentials before running):
#     # Replace with your live/demo account creds or comment out this block.
#     # Example:
#     success = connect_mt5()
#     print("Login:", success)
    
#     print("get_symbol_data(EURUSD):", get_symbol_data("EURUSD"))
#     # print("get_position_details(123456789):", get_position_details(4664692735))
#     # place_market_order(symbol= "EURUSD", side= "Sell", volume= 0.01, deviation= 20, magic  = 1000, comment = "Open via API")
#     print("get_open_positions():", get_open_positions())
    
#     # Example closing a position (replace ticket id):
#     print(close_order(4665510855))
    
    
