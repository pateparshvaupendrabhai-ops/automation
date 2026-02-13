"""
Configuration File
Replace these values with your actual MT5 credentials
"""

# MT5 Account Configuration
MT5_CONFIG = {
    'path': "C:\\MT5_ACCOUNTs\\ACCOUNT_1\\terminal64.exe",  # Optional: Specify path to MT5 terminal  
    'login': 102954929,          # Replace with your MT5 account number
    'password': '-4YhBoNt',  # Replace with your MT5 password
    'server': 'MetaQuotes-Demo'  # Replace with your broker's server name
}

# Trading Configuration
TRADE_CONFIG = {
    'default_lot': 0.01,         # Default lot size if not specified in webhook
    'magic_number': 234000,      # Unique identifier for this bot's trades
    'deviation': 20              # Max price deviation in points
}

# Webhook Security (Optional)
WEBHOOK_CONFIG = {
    'secret_key': ''  # Add to TradingView webhook URL as ?key=your-secret-key-here
}
