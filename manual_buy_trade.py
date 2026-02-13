"""
Manual BUY Trade Execution Script
Opens a BUY position with the same magic number as the bot
"""
import MetaTrader5 as mt5
import logging
from datetime import datetime
from config import MT5_CONFIG, TRADE_CONFIG

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def open_buy_trade(symbol='XAUUSD', lot=0.01, sl=None, tp=None):
    """
    Open a BUY trade manually
    
    Args:
        symbol (str): Trading symbol (default: XAUUSD)
        lot (float): Lot size (default: 0.01)
        sl (float): Stop Loss price (optional)
        tp (float): Take Profit price (optional)
    
    Returns:
        dict: Result of the trade execution
    """
    
    try:
        # Initialize MT5
        logger.info("=" * 70)
        logger.info("🔌 INITIALIZING MT5 CONNECTION")
        logger.info("=" * 70)
        logger.info(f"Account: {MT5_CONFIG['login']}")
        logger.info(f"Server: {MT5_CONFIG['server']}")
        
        if not mt5.initialize(
            path=MT5_CONFIG['path'],
            login=MT5_CONFIG['login'],
            password=MT5_CONFIG['password'],
            server=MT5_CONFIG['server']
        ):
            error = mt5.last_error()
            logger.error(f"❌ MT5 initialization failed: {error}")
            return {"status": "error", "message": f"MT5 init failed: {error}"}
        
        logger.info(f"✅ MT5 connected successfully")
        
        # Get account info
        account = mt5.account_info()
        logger.info(f"\n📊 ACCOUNT INFO")
        logger.info(f"   Balance: ${account.balance}")
        logger.info(f"   Equity: ${account.equity}")
        logger.info(f"   Free Margin: ${account.margin_free}")
        
        # Check symbol validity
        logger.info(f"\n📋 TRADE PARAMETERS")
        logger.info(f"   Symbol: {symbol}")
        logger.info(f"   Action: BUY")
        logger.info(f"   Lot Size: {lot}")
        logger.info(f"   Magic Number: {TRADE_CONFIG['magic_number']}")
        logger.info(f"   Stop Loss: {sl if sl else 'Not set'}")
        logger.info(f"   Take Profit: {tp if tp else 'Not set'}")
        
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            logger.error(f"❌ Symbol {symbol} not found or not available")
            mt5.shutdown()
            return {"status": "error", "message": f"Symbol {symbol} not available"}
        
        logger.info(f"   Symbol Status: ✅ Available")
        
        # Get current price
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            logger.error(f"❌ Failed to get price for {symbol}")
            mt5.shutdown()
            return {"status": "error", "message": f"Could not get price for {symbol}"}
        
        logger.info(f"   Current Ask Price: {tick.ask}")
        logger.info(f"   Current Bid Price: {tick.bid}")
        
        # Get filling mode
        filling_mode = mt5.ORDER_FILLING_FOK
        filling_modes = symbol_info.filling_mode
        if filling_modes & 2:
            filling_mode = mt5.ORDER_FILLING_IOC
        elif filling_modes & 4:
            filling_mode = mt5.ORDER_FILLING_RETURN
        
        logger.info(f"   Filling Mode: {'FOK' if filling_mode == mt5.ORDER_FILLING_FOK else 'IOC' if filling_mode == mt5.ORDER_FILLING_IOC else 'RETURN'}")
        
        # Prepare BUY order
        logger.info(f"\n📤 PREPARING BUY ORDER")
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": mt5.ORDER_TYPE_BUY,
            "price": tick.ask,
            "deviation": TRADE_CONFIG['deviation'],
            "magic": TRADE_CONFIG['magic_number'],
            "comment": "Manual BUY Trade",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": filling_mode,
        }
        
        # Add SL/TP if provided
        if sl:
            request["sl"] = float(sl)
            logger.info(f"   Stop Loss added: {sl}")
        if tp:
            request["tp"] = float(tp)
            logger.info(f"   Take Profit added: {tp}")
        
        logger.info(f"   Sending order...")
        
        # Send order
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            logger.error(f"❌ ORDER FAILED")
            logger.error(f"   Return Code: {result.retcode}")
            logger.error(f"   Comment: {result.comment}")
            mt5.shutdown()
            return {
                "status": "error",
                "message": f"Order failed: {result.comment}",
                "retcode": result.retcode
            }
        
        # Success
        logger.info(f"\n✅ BUY TRADE EXECUTED SUCCESSFULLY!")
        logger.info(f"=" * 70)
        logger.info(f"   Order ID/Ticket: {result.order}")
        logger.info(f"   Symbol: {symbol}")
        logger.info(f"   Volume: {result.volume} lots")
        logger.info(f"   Entry Price: {result.price}")
        logger.info(f"   Magic Number: {TRADE_CONFIG['magic_number']}")
        logger.info(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"=" * 70)
        
        mt5.shutdown()
        
        return {
            "status": "success",
            "message": "BUY trade executed successfully",
            "order_id": result.order,
            "symbol": symbol,
            "volume": result.volume,
            "price": result.price,
            "magic_number": TRADE_CONFIG['magic_number'],
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
    except Exception as e:
        logger.error(f"❌ ERROR: {str(e)}")
        mt5.shutdown()
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    import sys
    
    # Default parameters
    symbol = 'XAUUSD'
    lot = 0.01
    sl = None
    tp = None
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        symbol = sys.argv[1].upper()
    if len(sys.argv) > 2:
        lot = float(sys.argv[2])
    if len(sys.argv) > 3:
        sl = float(sys.argv[3])
    if len(sys.argv) > 4:
        tp = float(sys.argv[4])
    
    logger.info(f"\n🚀 MANUAL BUY TRADE SCRIPT")
    logger.info(f"   Usage: python manual_buy_trade.py [SYMBOL] [LOT] [SL] [TP]")
    logger.info(f"   Example: python manual_buy_trade.py XAUUSD 0.01 1.0500 1.0600\n")
    
    # Execute trade
    result = open_buy_trade(symbol=symbol, lot=lot, sl=sl, tp=tp)
    
    # Print result
    logger.info(f"\n📊 RESULT: {result}")
