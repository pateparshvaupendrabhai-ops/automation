"""
TRADING TIME CONFIGURATION GUIDE
================================

This guide explains the new trading window architecture that follows
Single Responsibility Principle (SRP).

FILES INVOLVED:
===============

1. time_config.py
   - Central configuration file for all time-based trading rules
   - Contains: Enable flag, start/end times, timezone, behavior settings
   - Easy to modify without touching core trading logic

2. trading_window_service.py
   - Service class responsible ONLY for time-based decisions
   - Contains: TradingWindowService class with all time-checking logic
   - Provides: is_trading_allowed(), can_open_trade(), can_close_trade(), etc.
   - Follows: Single Responsibility Principle (SRP)

3. mt5_trader.py
   - Main trading bot logic
   - Uses TradingWindowService instead of embedded time logic
   - Cleaner, more maintainable code

---

QUICK START
===========

To enable/disable trading window restrictions:

1. Open time_config.py
2. Set TRADING_WINDOW_ENABLED = True or False
3. If True, set your trading times:
   - TRADING_START_TIME = "HH:MM"   # 24-hour format
   - TRADING_END_TIME = "HH:MM"     # 24-hour format

That's it! Restart the bot and it will respect the new settings.

---

CONFIGURATION OPTIONS
=====================

TRADING_WINDOW_ENABLED (bool)
   True  = Bot trades ONLY during the specified time window
   False = Bot trades 24/7, ignoring all time restrictions
   
   Example (5 PM - 9 PM IST only):
   TRADING_WINDOW_ENABLED = True
   TRADING_START_TIME = "17:00"
   TRADING_END_TIME = "21:00"

TRADING_START_TIME (string)
   Format: "HH:MM" (24-hour format)
   Example: "17:00"  # 5 PM
   
TRADING_END_TIME (string)
   Format: "HH:MM" (24-hour format)
   Example: "21:00"  # 9 PM

TIMEZONE (string)
   Timezone identifier from pytz
   Examples:
   - "Asia/Kolkata"      (IST - Indian Standard Time)
   - "US/Eastern"        (EST/EDT)
   - "Europe/London"     (GMT/BST)
   - "Asia/Tokyo"        (JST)
   - "Europe/Paris"      (CET/CEST)

AFTER_WINDOW_BEHAVIOR (string)
   "close_only" = Close existing trades after window, don't open new ones
   "ignore"     = Ignore all alerts after window closes
   
   Default: "close_only" (recommended)

DEBUG_TIME_LOGS (bool)
   True  = Detailed time-based logging for debugging
   False = Minimal time logging
   
   Default: True (recommended during setup)

---

EXAMPLE CONFIGURATIONS
======================

Example 1: US Market Hours (9:30 AM - 4:00 PM EST)
------------------------------------------------------
TRADING_WINDOW_ENABLED = True
TRADING_START_TIME = "09:30"
TRADING_END_TIME = "16:00"
TIMEZONE = "US/Eastern"
AFTER_WINDOW_BEHAVIOR = "close_only"

Example 2: 24/7 Trading (No restrictions)
-------------------------------------------
TRADING_WINDOW_ENABLED = False
# Timezone and times don't matter

Example 3: European Hours (8 AM - 5 PM CET)
----------------------------------------------
TRADING_WINDOW_ENABLED = True
TRADING_START_TIME = "08:00"
TRADING_END_TIME = "17:00"
TIMEZONE = "Europe/Paris"
AFTER_WINDOW_BEHAVIOR = "close_only"

Example 4: Asian Market Hours (9 AM - 6 PM JST)
-------------------------------------------------
TRADING_WINDOW_ENABLED = True
TRADING_START_TIME = "09:00"
TRADING_END_TIME = "18:00"
TIMEZONE = "Asia/Tokyo"
AFTER_WINDOW_BEHAVIOR = "ignore"

---

HOW IT WORKS
============

When TRADING_WINDOW_ENABLED = True:

1. BEFORE TRADING WINDOW (e.g., 4:59 PM with 5 PM start)
   ✗ Alert received: IGNORED
   ✗ No action taken
   Message: "Trading will start at 17:00"

2. DURING TRADING WINDOW (e.g., 6:30 PM with 5 PM - 9 PM window)
   ✓ Alert received: ACCEPTED
   ✓ Trade opens normally
   ✓ Opposite trades close existing positions
   ✓ Same direction trades are rejected (one position rule)

3. AFTER WINDOW - close_only behavior (e.g., 9:01 PM)
   ↻ Alert received: PROCESSES SPECIALLY
   ✓ Closes existing trade (if any)
   ✗ DOES NOT open new trade
   Message: "Closing existing trade, no new trades allowed"

4. AFTER WINDOW - ignore behavior (e.g., 9:01 PM)
   ✗ Alert received: IGNORED
   ✗ No action taken
   Message: "Trading window closed"

---

TradingWindowService Methods
=============================

is_trading_allowed()
   Returns: dict with window status and trading permission
   Use: Check if any action should be taken
   
   Example response:
   {
       'allowed': True,
       'reason': 'Current time is within trading window',
       'current_time': '17:30:45 IST',
       'window_status': '✅ TRADING WINDOW ACTIVE',
       'action': 'trade'
   }

can_open_trade()
   Returns: dict with permission to open new trades
   Use: Check if new trade should be opened
   
   Example response:
   {
       'allowed': True,
       'reason': 'Current time is within trading window',
       'current_time': '17:30:45 IST',
       'status': '✅ TRADING WINDOW ACTIVE'
   }

can_close_trade()
   Returns: Always True (trades can always be closed)
   Use: Verify trade closing is allowed (always is)

should_close_and_ignore()
   Returns: dict with close/ignore instructions
   Use: For "close_only" after-window behavior
   
   Example response:
   {
       'should_close': True,
       'should_ignore_new': True,
       'reason': 'After trading window...'
   }

get_status_report()
   Returns: Complete trading window status
   Use: Get comprehensive overview
   
   Example response:
   {
       'enabled': True,
       'current_time': '17:30:45 IST',
       'timezone': 'Asia/Kolkata',
       'trading_window': '17:00 - 21:00',
       'window_status': '✅ TRADING WINDOW ACTIVE',
       'can_open_trade': True,
       'can_close_trade': True,
       'after_window_behavior': 'close_only',
       'reason': 'Current time is within trading window'
   }

---

ARCHITECTURE BENEFITS (SRP)
===========================

Single Responsibility Principle (SRP):
   Each class has ONE reason to change
   
   - time_config.py: Change if trading times/rules change
   - trading_window_service.py: Change if time-checking logic changes
   - mt5_trader.py: Change if MT5 trading logic changes
   
Benefits:
   ✓ Easy to modify time rules (just edit time_config.py)
   ✓ Reusable service (can use in other projects)
   ✓ Testable (isolation of concerns)
   ✓ Maintainable (clear responsibilities)
   ✓ Extensible (add features without breaking others)

---

COMMON MODIFICATIONS
====================

Change trading time window:
   1. Edit time_config.py
   2. Set TRADING_START_TIME and TRADING_END_TIME
   3. Restart webhook server

Enable 24/7 trading:
   1. Edit time_config.py
   2. Set TRADING_WINDOW_ENABLED = False
   3. Restart webhook server

Change timezone:
   1. Edit time_config.py
   2. Set TIMEZONE to your timezone
   3. Restart webhook server

Change post-window behavior:
   1. Edit time_config.py
   2. Set AFTER_WINDOW_BEHAVIOR = "close_only" or "ignore"
   3. Restart webhook server

Enable detailed logging:
   1. Edit time_config.py
   2. Set DEBUG_TIME_LOGS = True
   3. Restart webhook server

---

TROUBLESHOOTING
===============

Bot trading outside specified hours?
   ✓ Check if TRADING_WINDOW_ENABLED = True
   ✓ Verify TRADING_START_TIME and TRADING_END_TIME
   ✓ Check server time matches expected timezone
   ✓ Enable DEBUG_TIME_LOGS to see detailed logs

Trades not closing after window?
   ✓ Check AFTER_WINDOW_BEHAVIOR setting
   ✓ Verify "close_only" or "ignore" is set correctly
   ✓ Check mt5_trader.py logs for close errors

Wrong timezone?
   ✓ Check TIMEZONE value in time_config.py
   ✓ Use valid timezone from pytz.all_timezones
   ✓ Common IST timezone: "Asia/Kolkata"

Time format error?
   ✓ Use 24-hour format: "HH:MM"
   ✓ Valid: "17:00", "09:30", "23:59"
   ✓ Invalid: "5:00 PM", "17:00:00"

---

ADDITIONAL RESOURCES
====================

Timezone list: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones
pytz documentation: https://pytz.sourceforge.io/
24-hour format: https://en.wikipedia.org/wiki/24-hour_clock

---

Version: 1.0
Last Updated: 2026-02-12
Author: Trading Bot Team
"""
