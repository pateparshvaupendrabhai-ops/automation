# TradingView to MT5 Webhook Bot

Minimal Python bot that receives TradingView webhook alerts and executes trades in MetaTrader 5.

## Setup

### 1. Install Python packages
```bash
pip install -r requirements.txt
```

### 2. Configure MT5 Credentials
Edit `config.py` and add your MT5 account details:
```python
MT5_CONFIG = {
    'login': 12345678,          # Your MT5 account number
    'password': 'YourPassword',  # Your MT5 password
    'server': 'YourBroker-Demo'  # Your broker's server name
}
```

### 3. Run the bot
```bash
python webhook_server.py
```

The server will start on `http://localhost:5000`

## TradingView Webhook Setup

### 1. Make your webhook publicly accessible
Use one of these methods:
- **ngrok**: `ngrok http 5000` (gives you a public URL)
- **Deploy to cloud**: Railway, Render, Heroku, etc.

### 2. Configure TradingView Alert
In TradingView alert settings:

**Webhook URL:**
```
http://your-public-url/webhook
```

**Message (JSON format):**
```json
{
    "action": "{{strategy.order.action}}",
    "symbol": "{{ticker}}",
    "lot": 0.01
}
```

Or with SL/TP:
```json
{
    "action": "buy",
    "symbol": "EURUSD",
    "lot": 0.01,
    "sl": 1.0500,
    "tp": 1.0600
}
```

## Webhook Data Format

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| action | string | Yes | "buy" or "sell" |
| symbol | string | Yes | Trading symbol (e.g., "EURUSD") |
| lot | float | No | Lot size (default: 0.01) |
| sl | float | No | Stop loss price |
| tp | float | No | Take profit price |

## Testing

Check if bot is running:
```bash
curl http://localhost:5000/health
```

Test webhook manually:
```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{"action":"buy","symbol":"EURUSD","lot":0.01}'
```

## File Structure

```
├── webhook_server.py  # Flask server (receives webhooks)
├── mt5_trader.py      # MT5 trading logic
├── config.py          # Configuration (credentials)
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

## Next Steps

When you have your MT5 account:
1. Update `config.py` with real credentials
2. Test with demo account first
3. Deploy to a cloud server for 24/7 operation
4. Configure your TradingView webhook URL
5. Start sending alerts!

## Important Notes

- **Always test with demo account first**
- MT5 must be running on the same machine as this bot
- For production, deploy to a VPS with MT5 installed
- Add proper error handling and logging as needed
- Consider adding webhook authentication for security
