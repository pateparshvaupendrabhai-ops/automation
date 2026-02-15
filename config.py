"""
Configuration File
Replace these values with your actual MT5 credentials
"""

# MT5 Account Configuration
MT5_CONFIG = {
    'path': "C:\\MT5_ACCOUNTs\\ACCOUNT_8\\terminal64.exe",  # Optional: Specify path to MT5 terminal  
    'login': 11584989,          # Replace with your MT5 account number
    'password': 'e4MbmKDR!',  # Replace with your MT5 password
    'server': 'FundingPips2-SIM'  # Replace with your broker's server name
}

# Trading Configuration
TRADE_CONFIG = {
    'default_lot': 0.01,         # Default lot size if not specified in webhook
    'magic_number': 234001,      # Unique identifier for this bot's trades
    'deviation': 20              # Max price deviation in points
}

# Webhook Security (Optional)
WEBHOOK_CONFIG = {
    'secret_key': ''  # Add to TradingView webhook URL as ?key=your-secret-key-here
}
