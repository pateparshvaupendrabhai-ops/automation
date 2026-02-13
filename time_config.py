"""
Trading Time Configuration
Centralized time-based trading rules
"""

# ============================================================
# TRADING WINDOW SETTINGS
# ============================================================

# Enable/Disable trading window restrictions
# True  = Bot respects trading time window (only trades between START and END)
# False = Bot trades 24/7, ignoring time restrictions
TRADING_WINDOW_ENABLED = False

# Trading window times (IST - Indian Standard Time)
# Format: HH:MM (24-hour format)
TRADING_START_TIME = "17:00"  # 5 PM IST
TRADING_END_TIME = "21:00"    # 9 PM IST

# Timezone for all time checks
TIMEZONE = "Asia/Kolkata"  # IST (Indian Standard Time)

# ============================================================
# TRADING BEHAVIOR
# ============================================================

# What to do with trades after trading window ends (after TRADING_END_TIME)
# "close_only" = Close existing trades but don't open new ones
# "ignore"     = Ignore all alerts after window ends
AFTER_WINDOW_BEHAVIOR = "close_only"

# Enable detailed time logging
DEBUG_TIME_LOGS = True

# ============================================================
# EXAMPLE CONFIGURATIONS
# ============================================================

# Example 1: 24/7 Trading (all alerts accepted)
# TRADING_WINDOW_ENABLED = False

# Example 2: US Market Hours (9:30 AM - 4:00 PM EST)
# TRADING_START_TIME = "09:30"
# TRADING_END_TIME = "16:00"
# TIMEZONE = "US/Eastern"

# Example 3: European Hours (8 AM - 5 PM CET)
# TRADING_START_TIME = "08:00"
# TRADING_END_TIME = "17:00"
# TIMEZONE = "Europe/Paris"

# Example 4: Asian Hours (9 AM - 6 PM JST)
# TRADING_START_TIME = "09:00"
# TRADING_END_TIME = "18:00"
# TIMEZONE = "Asia/Tokyo"
