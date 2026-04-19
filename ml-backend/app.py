"""
Stock Prediction ML Backend
Flask API that returns AI-powered stock trend predictions
Run: python app.py
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import random
import math
import datetime
import time

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000", "http://localhost:5173"])

# ─── Dummy ML Model Simulation ─────────────────────────────────────────────
STOCK_PROFILES = {
    "AAPL":  {"base": 178.5,  "volatility": 0.023, "trend": "bullish",  "sector": "Technology"},
    "GOOGL": {"base": 141.2,  "volatility": 0.028, "trend": "bullish",  "sector": "Technology"},
    "MSFT":  {"base": 415.3,  "volatility": 0.019, "trend": "bullish",  "sector": "Technology"},
    "TSLA":  {"base": 245.7,  "volatility": 0.058, "trend": "volatile", "sector": "Automotive"},
    "AMZN":  {"base": 185.4,  "volatility": 0.031, "trend": "bullish",  "sector": "E-Commerce"},
    "NVDA":  {"base": 875.2,  "volatility": 0.045, "trend": "bullish",  "sector": "Semiconductors"},
    "META":  {"base": 503.1,  "volatility": 0.035, "trend": "bullish",  "sector": "Social Media"},
    "NFLX":  {"base": 612.8,  "volatility": 0.041, "trend": "neutral",  "sector": "Streaming"},
    "AMD":   {"base": 168.3,  "volatility": 0.052, "trend": "bullish",  "sector": "Semiconductors"},
    "BABA":  {"base": 73.6,   "volatility": 0.049, "trend": "bearish",  "sector": "E-Commerce"},
    "DIS":   {"base": 113.4,  "volatility": 0.026, "trend": "neutral",  "sector": "Entertainment"},
    "JPM":   {"base": 197.8,  "volatility": 0.021, "trend": "bullish",  "sector": "Finance"},
    "BRK":   {"base": 358.2,  "volatility": 0.015, "trend": "bullish",  "sector": "Conglomerate"},
    "SPOT":  {"base": 234.5,  "volatility": 0.044, "trend": "bullish",  "sector": "Streaming"},
    "UBER":  {"base": 72.3,   "volatility": 0.038, "trend": "bullish",  "sector": "Transportation"},
}

def generate_price_history(base_price, volatility, days=30):
    """Generate realistic-looking historical price data"""
    prices = []
    current = base_price * random.uniform(0.88, 0.97)
    
    for i in range(days):
        change_pct = random.gauss(0.001, volatility)
        current = current * (1 + change_pct)
        
        day_open  = current * random.uniform(0.995, 1.005)
        day_high  = current * random.uniform(1.002, 1.025)
        day_low   = current * random.uniform(0.975, 0.998)
        day_close = current
        volume    = int(random.uniform(15_000_000, 85_000_000))
        
        date = (datetime.datetime.now() - datetime.timedelta(days=days - i)).strftime('%Y-%m-%d')
        
        prices.append({
            "date":   date,
            "open":   round(day_open,  2),
            "high":   round(day_high,  2),
            "low":    round(day_low,   2),
            "close":  round(day_close, 2),
            "volume": volume,
        })
    
    return prices

def ml_predict(symbol, profile):
    """Simulate ML model prediction with confidence scores"""
    time.sleep(random.uniform(0.8, 1.5))  # Simulate processing
    
    base     = profile["base"]
    vol      = profile["volatility"]
    trend    = profile["trend"]
    
    trend_weights = {
        "bullish":  {"UP": 0.65, "HOLD": 0.25, "DOWN": 0.10},
        "bearish":  {"UP": 0.10, "HOLD": 0.25, "DOWN": 0.65},
        "neutral":  {"UP": 0.35, "HOLD": 0.40, "DOWN": 0.25},
        "volatile": {"UP": 0.45, "HOLD": 0.20, "DOWN": 0.35},
    }
    
    weights    = trend_weights.get(trend, trend_weights["neutral"])
    rand_val   = random.random()
    
    if rand_val < weights["UP"]:
        direction       = "UP"
        price_change    = random.uniform(0.8, 4.5)
        sentiment       = "Bullish"
        signal          = "BUY"
    elif rand_val < weights["UP"] + weights["HOLD"]:
        direction       = "HOLD"
        price_change    = random.uniform(-0.5, 0.5)
        sentiment       = "Neutral"
        signal          = "HOLD"
    else:
        direction       = "DOWN"
        price_change    = -random.uniform(0.8, 4.5)
        sentiment       = "Bearish"
        signal          = "SELL"
    
    confidence  = random.uniform(68, 94)
    target_7d   = round(base * (1 + price_change / 100), 2)
    target_30d  = round(base * (1 + price_change * 2.8 / 100), 2)
    rsi         = round(random.uniform(28, 78), 1)
    macd        = round(random.uniform(-3.5, 3.5), 3)
    ma_50       = round(base * random.uniform(0.92, 1.05), 2)
    ma_200      = round(base * random.uniform(0.85, 1.08), 2)
    
    return {
        "symbol":         symbol,
        "direction":      direction,
        "signal":         signal,
        "sentiment":      sentiment,
        "confidence":     round(confidence, 1),
        "current_price":  base,
        "target_7d":      target_7d,
        "target_30d":     target_30d,
        "price_change_pct": round(price_change, 2),
        "indicators": {
            "rsi":    rsi,
            "macd":   macd,
            "ma_50":  ma_50,
            "ma_200": ma_200,
        },
        "risk_level":    "HIGH" if vol > 0.04 else "MEDIUM" if vol > 0.025 else "LOW",
        "sector":         profile["sector"],
        "analysis_time":  datetime.datetime.now().isoformat(),
        "model_version":  "StockAI-v3.2.1",
    }

# ─── Routes ────────────────────────────────────────────────────────────────

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "success": True,
        "service": "Stock Prediction ML API",
        "version": "3.2.1",
        "status":  "operational",
        "timestamp": datetime.datetime.now().isoformat()
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """Main prediction endpoint"""
    data   = request.get_json()
    symbol = data.get('symbol', '').upper().strip()
    
    if not symbol:
        return jsonify({"success": False, "message": "Stock symbol is required."}), 400
    
    # Get profile (default for unknown stocks)
    profile = STOCK_PROFILES.get(symbol, {
        "base":       round(random.uniform(50, 500), 2),
        "volatility": round(random.uniform(0.02, 0.06), 3),
        "trend":      random.choice(["bullish", "bearish", "neutral", "volatile"]),
        "sector":     "Unknown"
    })
    
    try:
        prediction    = ml_predict(symbol, profile)
        price_history = generate_price_history(profile["base"], profile["volatility"])
        
        return jsonify({
            "success":       True,
            "prediction":    prediction,
            "price_history": price_history,
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Prediction failed: {str(e)}"}), 500

@app.route('/api/chart-data', methods=['GET'])
def chart_data():
    """Get chart data for a symbol"""
    symbol = request.args.get('symbol', 'AAPL').upper()
    period = request.args.get('period', '30')
    
    profile = STOCK_PROFILES.get(symbol, {
        "base": round(random.uniform(50, 500), 2),
        "volatility": 0.03,
        "trend": "neutral",
        "sector": "Unknown"
    })
    
    days    = int(period) if period.isdigit() else 30
    history = generate_price_history(profile["base"], profile["volatility"], days)
    
    return jsonify({
        "success": True,
        "symbol":  symbol,
        "period":  f"{days}d",
        "data":    history
    })

@app.route('/api/market-overview', methods=['GET'])
def market_overview():
    """Return market overview data"""
    overview = []
    for sym, profile in list(STOCK_PROFILES.items())[:8]:
        change_pct = random.uniform(-3.5, 4.5)
        price      = round(profile["base"] * (1 + change_pct / 100), 2)
        overview.append({
            "symbol":     sym,
            "price":      price,
            "change":     round(price - profile["base"], 2),
            "change_pct": round(change_pct, 2),
            "sector":     profile["sector"],
            "trending":   abs(change_pct) > 2.5,
        })
    
    return jsonify({"success": True, "market": overview})

@app.route('/api/search', methods=['GET'])
def search_stocks():
    """Search for stocks"""
    query   = request.args.get('q', '').upper()
    results = []
    
    for sym, profile in STOCK_PROFILES.items():
        if query in sym or query in profile["sector"].upper():
            results.append({
                "symbol": sym,
                "price":  profile["base"],
                "sector": profile["sector"],
                "trend":  profile["trend"],
            })
    
    return jsonify({"success": True, "results": results})

if __name__ == '__main__':
    print("""
  ╔═══════════════════════════════════════════╗
  ║  🤖 Stock Prediction ML API Running      ║
  ║  Port  : 5001                             ║
  ║  Health: http://localhost:5001/api/health ║
  ╚═══════════════════════════════════════════╝
    """)
    app.run(debug=True, port=5001, host='0.0.0.0')
