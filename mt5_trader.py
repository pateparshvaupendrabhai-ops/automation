"""
MT5 Trader
Handles all MetaTrader 5 trading operations
"""
import MetaTrader5 as mt5
import logging
from logging.handlers import RotatingFileHandler
import os
import time
from datetime import datetime
from config import MT5_CONFIG, TRADE_CONFIG
from trading_window_service import get_trading_window_service
import config
print("CONFIG FILE USED:", config.__file__)
print("MT5 PATH VALUE:", config.MT5_CONFIG['path'])

# Create logs directory
if not os.path.exists('logs'):
    os.makedirs('logs')

# Setup MT5 specific logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# File handler for trade logs
trade_handler = RotatingFileHandler(
    'logs/trades.log',
    maxBytes=10*1024*1024,
    backupCount=10
)
trade_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(trade_handler)

# Console handler
console = logging.StreamHandler()
console.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(console)


class MT5Trader:
    def __init__(self):
        """Initialize MT5 connection"""
        self.connected = False
        self.trading_window_service = get_trading_window_service()
        self.connect()
    
    def connect(self):
        """Connect to MT5"""
        try:
            logger.info(f"🔌 Attempting MT5 connection...")
            logger.info(f"   Account: {MT5_CONFIG['login']}")
            logger.info(f"   Server: {MT5_CONFIG['server']}")
            
            if not mt5.initialize(
                path=MT5_CONFIG['path'],  # Optional: Specify path to terminal if not in default location
                login=MT5_CONFIG['login'],
                password=MT5_CONFIG['password'],
                server=MT5_CONFIG['server']
            ):
                error = mt5.last_error()
                logger.error(f"❌ MT5 initialization failed: {error}")
                return False
            
            self.connected = True
            account_info = mt5.account_info()
            logger.info(f"✅ MT5 connected successfully")
            logger.info(f"   Account: {account_info.login}")
            logger.info(f"   Balance: ${account_info.balance}")
            logger.info(f"   Server: {account_info.server}")
            return True
            
        except Exception as e:
            logger.error(f"❌ MT5 connection error: {str(e)}")
            return False
    
    def check_connection(self):
        """Check if MT5 is connected and reconnect if needed"""
        try:
            # Check if terminal info is available
            terminal_info = mt5.terminal_info()
            
            # If terminal_info is None, MT5 is definitely disconnected
            if terminal_info is None:
                logger.warning("⚠️ MT5 terminal not responding, reconnecting...")
                self.connected = False
                return self.connect()
            
            # Additional check: try to get account info
            account_info = mt5.account_info()
            if account_info is None:
                logger.warning("⚠️ Cannot get account info, reconnecting...")
                self.connected = False
                return self.connect()
            
            # Check if terminal is connected to trade server
            if not terminal_info.connected:
                logger.warning("⚠️ Terminal not connected to server, reconnecting...")
                self.connected = False
                return self.connect()
            
            # Everything is good
            return True
            
        except Exception as e:
            logger.error(f"❌ Error checking MT5 connection: {e}, reconnecting...")
            self.connected = False
            return self.connect()
    
    def get_filling_mode(self, symbol):
        """Get the appropriate filling mode for the symbol"""
        try:
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                logger.warning(f"⚠️ Could not get symbol info for {symbol}, using FOK")
                return mt5.ORDER_FILLING_FOK
            
            # Check which filling modes are supported
            filling_modes = symbol_info.filling_mode
            
            # Try FOK first (most common for Forex)
            if filling_modes & 1:  # FOK
                logger.info(f"   Filling mode: FOK")
                return mt5.ORDER_FILLING_FOK
            # Then IOC
            elif filling_modes & 2:  # IOC
                logger.info(f"   Filling mode: IOC")
                return mt5.ORDER_FILLING_IOC
            # Finally RETURN
            elif filling_modes & 4:  # RETURN
                logger.info(f"   Filling mode: RETURN")
                return mt5.ORDER_FILLING_RETURN
            else:
                logger.info(f"   Filling mode: FOK (default)")
                return mt5.ORDER_FILLING_FOK
                
        except Exception as e:
            logger.warning(f"⚠️ Error getting filling mode: {e}, using FOK")
            return mt5.ORDER_FILLING_FOK
    
    def get_open_positions(self, symbol, magic_number=None):
        """Get all open positions for a specific symbol filtered by magic number.

        If `magic_number` is not provided, falls back to TRADE_CONFIG['magic_number'].
        """
        try:
            if magic_number is None:
                magic_number = TRADE_CONFIG.get('magic_number')

            # Get ALL positions first
            all_positions = mt5.positions_get()
            if all_positions is None:
                return []

            # Filter by symbol AND magic number (only bot's positions)
            bot_positions = [
                p for p in all_positions
                if p.symbol == symbol and p.magic == magic_number
            ]

            logger.info(f"   Found {len(bot_positions)} bot position(s) for {symbol} (magic: {magic_number})")
            return bot_positions

        except Exception as e:
            logger.error(f"❌ Error getting positions: {e}")
            return []
    
    def close_position(self, position):
        """Close a specific position"""
        try:
            symbol = position.symbol
            ticket = position.ticket
            volume = position.volume
            position_type = position.type
            
            # Determine close order type (opposite of position type)
            if position_type == mt5.POSITION_TYPE_BUY:
                order_type = mt5.ORDER_TYPE_SELL
                price = mt5.symbol_info_tick(symbol).bid
            else:
                order_type = mt5.ORDER_TYPE_BUY
                price = mt5.symbol_info_tick(symbol).ask
            
            # Get filling mode
            filling_mode = self.get_filling_mode(symbol)
            
            # Prepare close request
            close_request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type,
                "position": ticket,
                "price": price,
                "deviation": TRADE_CONFIG['deviation'],
                "magic": TRADE_CONFIG['magic_number'],
                "comment": "Close opposite position",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": filling_mode,
            }
            
            logger.info(f"🔄 Closing position #{ticket}: {symbol} {volume} lots @ {price}")
            result = mt5.order_send(close_request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"❌ Failed to close position #{ticket}: {result.comment}")
                return False
            
            logger.info(f"✅ Position #{ticket} closed successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error closing position: {e}")
            return False
    
    def close_opposite_positions(self, symbol, new_action):
        """
        Check and manage positions for the symbol.
        Returns:
            - True: Proceed with opening new trade (no same-direction position exists)
            - False: Skip opening new trade (same-direction position already exists)
        """
        try:
            positions = self.get_open_positions(symbol)
            if not positions:
                logger.info(f"   No existing bot positions for {symbol}")
                return True  # No positions, proceed with new trade
            
            if len(positions) > 1:
                logger.error(f"❌ CRITICAL: Found {len(positions)} positions! Should only have 1. Aborting.")
                return False
            
            current_position = positions[0]
            position_direction = "buy" if current_position.type == mt5.POSITION_TYPE_BUY else "sell"
            
            logger.info(f"   Existing position: {position_direction.upper()} {current_position.volume} lots (Ticket #{current_position.ticket})")
            
            # If same direction, skip the new trade
            if position_direction == new_action.lower():
                logger.warning(f"⚠️ ALERT IGNORED: {new_action.upper()} position already exists!")
                logger.warning(f"   Existing: {position_direction.upper()} {current_position.volume} lots @ Ticket #{current_position.ticket}")
                logger.warning(f"   Reason: Only one position allowed at a time")
                return False  # Skip opening new trade
            
            # If opposite direction, close it
            logger.info(f"⚠️ Opposite position detected! Closing {position_direction.upper()} position...")
            if not self.close_position(current_position):
                logger.error(f"❌ Failed to close opposite position, aborting new trade")
                return False  # Failed to close, don't open new trade
            
            # Wait for position to fully close
            logger.info(f"⏳ Waiting 0.3s for position to close...")
            time.sleep(0.3)
            
            # Re-check to ensure position is actually closed
            logger.info(f"🔍 Re-checking positions after close...")
            positions_after = self.get_open_positions(symbol)
            if len(positions_after) > 0:
                logger.error(f"❌ Position still open after close attempt! Aborting new trade.")
                logger.error(f"   Remaining positions: {len(positions_after)}")
                return False
            
            logger.info(f"✅ Position verified closed, proceeding with {new_action.upper()} trade")
            return True  # Safe to open new trade
            
        except Exception as e:
            logger.error(f"❌ Error checking/closing positions: {e}")
            return False
    
    def execute_trade(self, webhook_data):
        """
        Execute trade based on webhook data using TradingWindowService
        
        Expected webhook_data format:
        {
            "action": "buy" or "sell",
            "symbol": "EURUSD",
            "lot": 0.01,
            "sl": 1.0500,  # optional
            "tp": 1.0600   # optional
        }
        
        Trading Window is managed by TradingWindowService (time_config.py)
        """
        if not self.check_connection():
            raise Exception("MT5 not connected")
        
        # Parse webhook data
        action = webhook_data.get('action', '').lower()
        symbol = webhook_data.get('symbol')
        lot = float(webhook_data.get('lot', TRADE_CONFIG['default_lot']))
        sl = webhook_data.get('sl')
        tp = webhook_data.get('tp')
        
        # Validate
        logger.info(f"📋 Validating trade parameters...")
        if action not in ['buy', 'sell']:
            logger.error(f"❌ Invalid action: {action}")
            raise ValueError(f"Invalid action: {action}")
        
        if not symbol:
            logger.error(f"❌ Symbol is missing")
            raise ValueError("Symbol is required")
        
        logger.info(f"   Action: {action.upper()}")
        logger.info(f"   Symbol: {symbol}")
        logger.info(f"   Lot: {lot}")
        logger.info(f"   SL: {sl if sl else 'Not set'}")
        logger.info(f"   TP: {tp if tp else 'Not set'}")
        
        # ===== CHECK TRADING WINDOW (Delegated to TradingWindowService) =====
        window_check = self.trading_window_service.is_trading_allowed()
        can_open = self.trading_window_service.can_open_trade()
        should_close_ignore = self.trading_window_service.should_close_and_ignore()
        
        current_time = window_check['current_time']
        
        # ===== HANDLE DIFFERENT TIME SCENARIOS =====
        
        # Scenario 1: Window disabled - Trade 24/7
        if not self.trading_window_service.enabled:
            logger.info(f"\n🔓 Trading window disabled - accepting all trades")
            # Proceed to normal trade execution below
        
        # Scenario 2: Window enabled but trading NOT allowed
        elif not window_check['allowed'] and window_check['action'] == 'ignore':
            logger.warning(f"\n{'⛔' if 'BEFORE' in window_check['window_status'] else '⏱️'} ALERT IGNORED: {window_check['reason']}")
            logger.warning(f"   Status: {window_check['window_status']}")
            return {
                "status": "ignored",
                "reason": window_check['reason'],
                "message": f"Alert received but not in trading window. {window_check['reason']}",
                "symbol": symbol,
                "action": action,
                "timestamp": current_time
            }
        
        # Scenario 3: After window - Close only, don't open new
        elif should_close_ignore['should_close'] and should_close_ignore['should_ignore_new']:
            logger.warning(f"\n⏸️ POST-WINDOW MODE: {window_check['reason']}")
            logger.info(f"   Status: {window_check['window_status']}")
            logger.info(f"   Action: Will close existing trade if any, but NOT open new one")
            
            positions = self.get_open_positions(symbol)
            if positions:
                logger.info(f"🔍 Found open position(s) for {symbol}")
                current_position = positions[0]
                position_direction = "BUY" if current_position.type == mt5.POSITION_TYPE_BUY else "SELL"
                
                logger.info(f"   Closing {position_direction} position (Ticket #{current_position.ticket})...")
                if self.close_position(current_position):
                    logger.info(f"✅ Position closed successfully (post-window)")
                    return {
                        "status": "closed",
                        "reason": "Trading window closed",
                        "message": f"Existing {position_direction} position closed. No new trades will be opened.",
                        "symbol": symbol,
                        "action": action,
                        "closed_ticket": current_position.ticket,
                        "timestamp": current_time
                    }
                else:
                    logger.error(f"❌ Failed to close position")
                    return {
                        "status": "error",
                        "reason": "Failed to close position after trading window",
                        "message": "Could not close existing position",
                        "symbol": symbol,
                        "timestamp": current_time
                    }
            else:
                logger.info(f"   No open positions to close, ignoring trade signal")
                return {
                    "status": "ignored",
                    "reason": "Trading window closed and no open position to close",
                    "message": window_check['reason'],
                    "symbol": symbol,
                    "action": action,
                    "timestamp": current_time
                }
        
        # ===== WITHIN TRADING WINDOW - NORMAL TRADE EXECUTION =====
        logger.info(f"\n✅ {window_check['window_status']}")
        logger.info(f"   Status: Trading allowed")
        
        # Check and close opposite positions if any
        logger.info(f"🔍 Checking for existing positions...")
        should_proceed = self.close_opposite_positions(symbol, action)
        
        if not should_proceed:
            logger.info(f"🚫 Trade skipped - same direction position already exists")
            return {
                "status": "ignored",
                "reason": f"{action.upper()} position already exists for {symbol}",
                "message": "Alert logged but trade not executed (only one position allowed)",
                "symbol": symbol,
                "action": action,
                "timestamp": current_time
            }
        
        # Prepare order
        order_type = mt5.ORDER_TYPE_BUY if action == 'buy' else mt5.ORDER_TYPE_SELL
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            logger.error(f"❌ Failed to get price for {symbol}")
            raise ValueError(f"Invalid symbol or symbol not available: {symbol}")
            
        price = tick.ask if action == 'buy' else tick.bid
        logger.info(f"💰 Current price: {price}")
        
        # Get appropriate filling mode for this symbol
        filling_mode = self.get_filling_mode(symbol)
        
        logger.info(f"🔑 Using Magic Number: {TRADE_CONFIG['magic_number']}")
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot,
            "type": order_type,
            "price": price,
            "deviation": TRADE_CONFIG['deviation'],
            "magic": TRADE_CONFIG['magic_number'],  # CRITICAL: Identifies bot's trades
            "comment": "TradingView Webhook",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": filling_mode,
        }
        
        # Add SL/TP if provided
        if sl:
            request["sl"] = float(sl)
        if tp:
            request["tp"] = float(tp)
        
        # Send order
        logger.info(f"📤 Sending order to MT5...")
        logger.info(f"   Request: {request}")
        
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            logger.error(f"❌ Order failed - Return code: {result.retcode}")
            logger.error(f"   Comment: {result.comment}")
            logger.error(f"   Request: {result.request}")
            raise Exception(f"Order failed: {result.comment} (retcode: {result.retcode})")
        
        # Log successful trade
        logger.info(f"✅ Trade executed successfully!")
        logger.info(f"   Order ID: {result.order}")
        logger.info(f"   Volume: {result.volume}")
        logger.info(f"   Price: {result.price}")
        logger.info(f"   Type: {action.upper()}")
        logger.info(f"   Symbol: {symbol}")
        logger.info(f"   Comment: {result.comment}")
        
        return {
            "status": "executed",
            "order_id": result.order,
            "volume": result.volume,
            "price": result.price,
            "symbol": symbol,
            "action": action,
            "timestamp": current_time
        }
    
    def __del__(self):
        """Cleanup MT5 connection"""
        if self.connected:
            mt5.shutdown()
            logger.info("🔌 MT5 connection closed")
