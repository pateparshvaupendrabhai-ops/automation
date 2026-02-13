"""
TradingView Webhook Server
Receives alerts from TradingView and triggers MT5 trades
"""
from flask import Flask, request, jsonify
from mt5_trader import MT5Trader
import logging
from logging.handlers import RotatingFileHandler
import os
from datetime import datetime
import json

# Create logs directory if it doesn't exist
if not os.path.exists('logs'):
    os.makedirs('logs')

# Setup logging with both file and console handlers
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# File handler - rotates at 10MB, keeps 10 backup files
file_handler = RotatingFileHandler(
    'logs/webhook.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=10
)
file_handler.setLevel(logging.INFO)
file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(file_formatter)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
console_handler.setFormatter(console_formatter)

# Add handlers to logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Detailed webhook logger for JSON tracking
webhook_logger = logging.getLogger('webhook_details')
webhook_logger.setLevel(logging.INFO)
webhook_file_handler = RotatingFileHandler(
    'logs/webhook_alerts.log',
    maxBytes=10*1024*1024,
    backupCount=10
)
webhook_file_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
webhook_logger.addHandler(webhook_file_handler)
webhook_logger.addHandler(console_handler)

app = Flask(__name__)
trader = MT5Trader()


@app.route('/webhook', methods=['POST'])
def webhook():
    """Receive TradingView webhook and execute trade"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    data = None
    
    try:
        # Log raw incoming request first
        logger.info("="*60)
        logger.info(f"WEBHOOK RECEIVED at {timestamp}")
        logger.info(f"Content-Type: {request.content_type}")
        logger.info(f"Content-Length: {request.content_length}")
        logger.info(f"Raw body: {request.data}")
        logger.info(f"Source IP: {request.remote_addr}")
        
        # Try multiple methods to parse JSON
        # Reject empty body
        try:
            if not request.data:
                return jsonify({"status": "ignored", "reason": "empty body"}), 200

            # Reject non-JSON
            if not request.is_json:
                return jsonify({"status": "ignored", "reason": "not json"}), 200

            try:
                data = request.get_json(force=True)
            except Exception:
                return jsonify({"status": "ignored", "reason": "invalid json"}), 200

            logging.info(f"ALERT RECEIVED: {data}")
        except:
            pass
        
        if not data:
            # Method 2: Manual JSON parsing
            try:
                raw_body = request.data.decode('utf-8')
                logger.info(f"Decoded body: {raw_body}")
                data = json.loads(raw_body)
            except Exception as e:
                logger.error(f"Failed to parse JSON: {e}")
                raise ValueError(f"Invalid JSON data received: {e}")
        
        if not data:
            raise ValueError("No data received in webhook")
        
        # Log parsed data
        logger.info(f"Parsed data: {json.dumps(data, indent=2)}")
        logger.info(f"Headers: {dict(request.headers)}")
        
        # Log to dedicated webhook file
        webhook_logger.info("="*80)
        webhook_logger.info(f"ALERT RECEIVED: {json.dumps(data)}")
        webhook_logger.info(f"Source: {request.remote_addr}")
        
        # Execute trade
        logger.info(f"Executing trade: {data.get('action', 'N/A').upper()} {data.get('symbol', 'N/A')} @ {data.get('lot', 'default')} lots")
        result = trader.execute_trade(data)
        
        # Check if trade was ignored (same direction position exists)
        if result.get('status') == 'ignored':
            logger.warning(f"[IGNORED] ALERT IGNORED: {result.get('reason')}")
            logger.warning(f"   Details: {json.dumps(result, indent=2)}")
            webhook_logger.warning(f"ALERT IGNORED: {json.dumps(result)}")
            logger.info("="*60)
            
            return jsonify({
                "status": "ignored",
                "message": result.get('message'),
                "result": result,
                "timestamp": timestamp
            }), 200
        
        # Log successful trade
        logger.info(f"[SUCCESS] TRADE SUCCESS: Order #{result.get('order_id')}")
        logger.info(f"   Details: {json.dumps(result, indent=2)}")
        webhook_logger.info(f"TRADE EXECUTED: {json.dumps(result)}")
        logger.info("="*60)
        
        return jsonify({
            "status": "success",
            "message": "Trade executed",
            "result": result,
            "timestamp": timestamp
        }), 200
        
    except Exception as e:
        # Log error with full details
        logger.error("="*60)
        logger.error(f"[ERROR] ERROR at {timestamp}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(f"Error message: {str(e)}")
        logger.error(f"Raw body: {request.data if request else 'N/A'}")
        logger.error(f"Parsed data: {data if data else 'N/A'}")
        logger.error("="*60)
        
        webhook_logger.error(f"TRADE FAILED: {str(e)} | Data: {data if data else 'N/A'}")
        
        return jsonify({
            "status": "error",
            "message": str(e),
            "raw_body": str(request.data) if request else None,
            "timestamp": timestamp
        }), 400


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    mt5_status = trader.check_connection()
    return jsonify({
        "status": "healthy" if mt5_status else "unhealthy",
        "mt5_connected": mt5_status
    }), 200


if __name__ == '__main__':
    # Log startup
    logger.info("="*60)
    logger.info("[STARTUP] TradingView Webhook Server Starting...")
    logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Logs directory: {os.path.abspath('logs')}")
    logger.info("="*60)
    
    # Run on port 5000
    app.run(host='0.0.0.0', port=5000, debug=False)
