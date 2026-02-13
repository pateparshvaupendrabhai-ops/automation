"""
Trading Window Configuration Checker
Quick utility to inspect and validate trading window configuration
"""

import logging
from time_config import (
    TRADING_WINDOW_ENABLED,
    TRADING_START_TIME,
    TRADING_END_TIME,
    TIMEZONE,
    AFTER_WINDOW_BEHAVIOR,
    DEBUG_TIME_LOGS
)
from trading_window_service import get_trading_window_service

logger = logging.getLogger(__name__)


def print_configuration():
    """Print current trading window configuration"""
    print("\n" + "=" * 70)
    print("📋 TRADING WINDOW CONFIGURATION")
    print("=" * 70)
    print(f"\nStatus: {'✅ ENABLED' if TRADING_WINDOW_ENABLED else '❌ DISABLED'}")
    
    if TRADING_WINDOW_ENABLED:
        print(f"\nTiming:")
        print(f"  Start: {TRADING_START_TIME}")
        print(f"  End:   {TRADING_END_TIME}")
        print(f"\nTimezone: {TIMEZONE}")
        print(f"After-Window Behavior: {AFTER_WINDOW_BEHAVIOR}")
        print(f"Debug Logs: {'ON' if DEBUG_TIME_LOGS else 'OFF'}")
    else:
        print("\nNote: Trading window is disabled.")
        print("Bot will trade 24/7, ignoring all time restrictions.")
    
    print("\n" + "=" * 70)


def print_status():
    """Print current trading status"""
    service = get_trading_window_service()
    status = service.get_status_report()
    
    print("\n" + "=" * 70)
    print("📊 CURRENT TRADING STATUS")
    print("=" * 70)
    print(f"\nCurrent Time: {status['current_time']}")
    print(f"Timezone: {status['timezone']}")
    print(f"Window: {status['trading_window']}")
    print(f"Status: {status['window_status']}")
    print(f"\nCan Open Trade: {'✅ YES' if status['can_open_trade'] else '❌ NO'}")
    print(f"Can Close Trade: {'✅ YES' if status['can_close_trade'] else '❌ NO'}")
    print(f"Reason: {status['reason']}")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    print_configuration()
    print_status()
