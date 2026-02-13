"""
Trading Window Service
Handles all time-based trading decisions following Single Responsibility Principle
"""

import logging
from datetime import datetime, time as datetime_time
import pytz
from time_config import TRADING_WINDOW_ENABLED, TRADING_START_TIME, TRADING_END_TIME, TIMEZONE, AFTER_WINDOW_BEHAVIOR, DEBUG_TIME_LOGS

logger = logging.getLogger(__name__)


class TradingWindowService:
    """
    Service class responsible ONLY for time-based trading decisions.
    Follows Single Responsibility Principle.
    
    Responsibilities:
    - Check if current time is within trading window
    - Check if trading window is enabled
    - Determine the action to take based on current time
    - Provide clear feedback about trading window status
    """
    
    def __init__(self):
        """Initialize the trading window service"""
        self.enabled = TRADING_WINDOW_ENABLED
        self.timezone = pytz.timezone(TIMEZONE)
        self.start_time = self._parse_time(TRADING_START_TIME)
        self.end_time = self._parse_time(TRADING_END_TIME)
        self.after_window_behavior = AFTER_WINDOW_BEHAVIOR
        self.debug = DEBUG_TIME_LOGS
        
        self._log_initialization()
    
    def _parse_time(self, time_string):
        """
        Parse time string in HH:MM format to datetime.time object
        
        Args:
            time_string (str): Time in format "HH:MM"
        
        Returns:
            datetime.time: Parsed time object
        """
        try:
            hours, minutes = map(int, time_string.split(':'))
            return datetime_time(hours, minutes, 0)
        except ValueError:
            logger.error(f"❌ Invalid time format: {time_string}. Use HH:MM (24-hour)")
            raise ValueError(f"Invalid time format: {time_string}")
    
    def _log_initialization(self):
        """Log initialization details"""
        logger.info("=" * 70)
        logger.info("⏰ TRADING WINDOW SERVICE INITIALIZED")
        logger.info("=" * 70)
        logger.info(f"Status: {'✅ ENABLED' if self.enabled else '❌ DISABLED'}")
        if self.enabled:
            logger.info(f"Window: {self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')} {TIMEZONE}")
            logger.info(f"After-Window Behavior: {self.after_window_behavior}")
        else:
            logger.info("Note: Trading window is disabled. Bot will trade 24/7.")
        logger.info("=" * 70)
    
    def get_current_time(self):
        """
        Get current time in configured timezone
        
        Returns:
            dict: Contains datetime object and formatted time string
        """
        current_dt = datetime.now(self.timezone)
        return {
            "datetime": current_dt,
            "time": current_dt.time(),
            "formatted": current_dt.strftime('%H:%M:%S %Z'),
            "timezone": TIMEZONE
        }
    
    def is_trading_allowed(self):
        """
        Check if trading is allowed at current time
        
        Returns:
            dict: {
                'allowed': bool,
                'reason': str,
                'current_time': str,
                'window_status': str,
                'action': str  # 'trade', 'close_only', or 'ignore'
            }
        """
        # If window is disabled, always allow trading
        if not self.enabled:
            current_info = self.get_current_time()
            result = {
                'allowed': True,
                'reason': 'Trading window is disabled',
                'current_time': current_info['formatted'],
                'window_status': '🔓 WINDOW DISABLED (24/7 Trading)',
                'action': 'trade'
            }
            if self.debug:
                self._log_trading_status(result)
            return result
        
        # Window is enabled, check current time
        current_info = self.get_current_time()
        current_time = current_info['time']
        
        # Check if within trading window
        if self.start_time <= current_time < self.end_time:
            result = {
                'allowed': True,
                'reason': 'Current time is within trading window',
                'current_time': current_info['formatted'],
                'window_status': f"✅ TRADING WINDOW ACTIVE ({self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')})",
                'action': 'trade'
            }
        # Before trading window
        elif current_time < self.start_time:
            result = {
                'allowed': False,
                'reason': f'Before trading window (starts at {self.start_time.strftime("%H:%M")})',
                'current_time': current_info['formatted'],
                'window_status': f"❌ BEFORE WINDOW (opens at {self.start_time.strftime('%H:%M')})",
                'action': 'ignore'
            }
        # After trading window
        else:
            result = {
                'allowed': False if self.after_window_behavior == 'ignore' else True,
                'reason': f'After trading window (closed at {self.end_time.strftime("%H:%M")})',
                'current_time': current_info['formatted'],
                'window_status': f"⏸️ AFTER WINDOW (closed at {self.end_time.strftime('%H:%M')})",
                'action': self.after_window_behavior
            }
        
        if self.debug:
            self._log_trading_status(result)
        
        return result
    
    def can_open_trade(self):
        """
        Check if a NEW trade can be opened
        
        Returns:
            dict: {
                'allowed': bool,
                'reason': str,
                'current_time': str,
                'status': str
            }
        """
        window_status = self.is_trading_allowed()
        
        can_open = (window_status['allowed'] and window_status['action'] == 'trade')
        
        return {
            'allowed': can_open,
            'reason': window_status['reason'],
            'current_time': window_status['current_time'],
            'status': window_status['window_status']
        }
    
    def can_close_trade(self):
        """
        Check if an existing trade can be closed
        (Always allowed, regardless of window status)
        
        Returns:
            dict: {
                'allowed': bool,
                'reason': str,
                'current_time': str
            }
        """
        return {
            'allowed': True,
            'reason': 'Trade closing is always allowed',
            'current_time': self.get_current_time()['formatted']
        }
    
    def should_close_and_ignore(self):
        """
        Check if bot should close existing trade but ignore new signals
        (Used for "close_only" behavior after window)
        
        Returns:
            dict: {
                'should_close': bool,
                'should_ignore_new': bool,
                'reason': str
            }
        """
        if not self.enabled:
            return {
                'should_close': False,
                'should_ignore_new': False,
                'reason': 'Window disabled - normal trading'
            }
        
        window_status = self.is_trading_allowed()
        is_after_window = window_status['action'] == 'close_only'
        
        return {
            'should_close': is_after_window,
            'should_ignore_new': is_after_window,
            'reason': window_status['reason'] if is_after_window else 'Within trading window'
        }
    
    def _log_trading_status(self, status_dict):
        """Helper method to log trading status"""
        if not self.debug:
            return
        
        logger.info("\n" + "=" * 70)
        logger.info(f"⏰ TRADING WINDOW CHECK")
        logger.info("=" * 70)
        logger.info(f"Current Time: {status_dict['current_time']}")
        logger.info(f"Window Status: {status_dict['window_status']}")
        logger.info(f"Allowed: {'✅ YES' if status_dict['allowed'] else '❌ NO'}")
        logger.info(f"Reason: {status_dict['reason']}")
        logger.info(f"Action: {status_dict['action']}")
        logger.info("=" * 70 + "\n")
    
    def get_status_report(self):
        """
        Get a comprehensive status report of the trading window
        
        Returns:
            dict: Full trading window status
        """
        current_info = self.get_current_time()
        window_check = self.is_trading_allowed()
        open_check = self.can_open_trade()
        close_check = self.can_close_trade()
        close_ignore_check = self.should_close_and_ignore()
        
        return {
            'enabled': self.enabled,
            'current_time': current_info['formatted'],
            'timezone': current_info['timezone'],
            'trading_window': f"{self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}",
            'window_status': window_check['window_status'],
            'can_open_trade': open_check['allowed'],
            'can_close_trade': close_check['allowed'],
            'after_window_behavior': self.after_window_behavior,
            'reason': window_check['reason']
        }


# Singleton instance
_trading_window_service = None


def get_trading_window_service():
    """
    Get or create the trading window service singleton
    
    Returns:
        TradingWindowService: Singleton instance
    """
    global _trading_window_service
    if _trading_window_service is None:
        _trading_window_service = TradingWindowService()
    return _trading_window_service
