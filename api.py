import os
import requests
from flask import Flask, request, jsonify
from datetime import datetime, timedelta

app = Flask(__name__)

# 🔑 Teri API Key
VALID_KEY = "@x_TRACEOWNER"

# Original API details
ORIGINAL_API_URL = "http://uersxinfo.in/api"
ORIGINAL_KEY = "jsjdne"

# 📊 Daily limit tracker (in-memory)
# Structure: { "term": {"count": 5, "date": "2026-07-31"} }
daily_limits = {}
DAILY_LIMIT = 10

def get_today():
    return datetime.utcnow().strftime("%Y-%m-%d")

def check_and_update_limit(term):
    """Check if term can be searched today, update count if allowed"""
    today = get_today()
    
    # Reset if it's a new day
    if term not in daily_limits or daily_limits[term]['date'] != today:
        daily_limits[term] = {'count': 0, 'date': today}
    
    # Check limit
    if daily_limits[term]['count'] >= DAILY_LIMIT:
        return False, daily_limits[term]['count']
    
    # Increment count
    daily_limits[term]['count'] += 1
    return True, daily_limits[term]['count']

@app.route('/')
def home():
    return jsonify({
        "status": True,
        "message": "UsersX Info API is working! (Daily Limit: 10)",
        "developer": "@x_TRACEOWNER",
        "credit": "Shruuu",
        "daily_limit": DAILY_LIMIT,
        "endpoints": {
            "info": "/api?key=YOUR_KEY&type=uers&term=PHONE_NUMBER"
        },
        "example": "/api?key=@mtcode&type=uers&term=8328548512"
    })

@app.route('/api')
def users_info():
    # Get parameters
    key = request.args.get('key')
    term = request.args.get('term')
    query_type = request.args.get('type', 'uers')
    
    # 🔐 Key verify
    if not key:
        return jsonify({
            "status": False,
            "error": "Missing API Key!",
            "developer": "@x_TRACEOWNER",
            "credit": "Shruuu"
        }), 400
        
    if key != VALID_KEY:
        return jsonify({
            "status": False,
            "error": "Invalid API Key!",
            "developer": "@x_TRACEOWNER",
            "credit": "Shruuu"
        }), 401
    
    if not term:
        return jsonify({
            "status": False,
            "error": "Missing 'term' parameter!",
            "developer": "@x_TRACEOWNER",
            "credit": "x_TRACE"
        }), 400
    
    # 📊 Check daily limit
    allowed, used_today = check_and_update_limit(term)
    if not allowed:
        return jsonify({
            "status": False,
            "error": f"Daily limit reached! You have used {used_today}/{DAILY_LIMIT} searches for this number today.",
            "developer": "@x_TRACEOWNER",
            "credit": "Shruuu",
            "daily_limit": DAILY_LIMIT,
            "used_today": used_today,
            "remaining": 0
        }), 429
    
    # Forward to original API
    params = {
        'key': ORIGINAL_KEY,
        'type': query_type,
        'term': term
    }
    
    try:
        response = requests.get(ORIGINAL_API_URL, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        # 🔥 Remove original developer field
        if isinstance(data, dict):
            data.pop('developer', None)
            # Add our branding + limit info
            data['developer'] = '@x_TRACEOWNER'
            data['credit'] = 'Shruuu'
            data['daily_limit'] = DAILY_LIMIT
            data['used_today'] = used_today
            data['remaining'] = DAILY_LIMIT - used_today
            
        return jsonify(data)
        
    except requests.exceptions.Timeout:
        return jsonify({
            "status": False,
            "error": "Server is busy! Please try again after some time.",
            "developer": "@x_TRACEOWNER",
            "credit": "Shruuu"
        }), 504
        
    except requests.exceptions.ConnectionError:
        return jsonify({
            "status": False,
            "error": "Network issue! Please check your connection.",
            "developer": "@x_TRACEOWNER",
            "credit": "Shruuu"
        }), 503
        
    except requests.exceptions.RequestException as e:
        return jsonify({
            "status": False,
            "error": "Service temporarily unavailable. Please try again later.",
            "developer": "@x_TRACEOWNER",
            "credit": "Shruuu"
        }), 500
        
    except Exception as e:
        return jsonify({
            "status": False,
            "error": "Something went wrong. Please try again later.",
            "developer": "@x_TRACEOWNER",
            "credit": "Shruuu"
        }), 500

@app.route('/api/limit/<term>')
def check_limit(term):
    """Check remaining limit for a term"""
    today = get_today()
    if term in daily_limits and daily_limits[term]['date'] == today:
        used = daily_limits[term]['count']
    else:
        used = 0
    
    return jsonify({
        "term": term,
        "daily_limit": DAILY_LIMIT,
        "used_today": used,
        "remaining": DAILY_LIMIT - used,
        "developer": "@x_TRACEOWNER",
        "credit": "Shruuu"
    })

@app.route('/api/<path:path>')
def catch_all(path):
    return jsonify({
        "status": False,
        "error": "Invalid endpoint. Use /api?key=YOUR_KEY&type=uers&term=PHONE_NUMBER",
        "developer": "@x_TRACEOWNER",
        "credit": "Shruuu"
    }), 404

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": False,
        "error": "Endpoint not found",
        "developer": "@x_TRACEOWNER",
        "credit": "Shruuu"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "status": False,
        "error": "Internal server error",
        "developer": "@x_TRACEOWNER",
        "credit": "Shruuu"
    }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))