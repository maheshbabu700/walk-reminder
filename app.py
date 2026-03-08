from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

app = Flask(__name__)
CORS(app) 

# --- Database Configuration ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///walkreminder.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Database Model (Table) ---
class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(50), nullable=False)  # 'Active', 'Idle', or 'Response'
    took_walk = db.Column(db.Boolean, nullable=True)       # True if walked, False if dismissed
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

# Create the database file when the app starts
with app.app_context():
    db.create_all()

# --- API Endpoints & Routes ---

# This serves your frontend HTML page
@app.route('/')
def home():
    return render_template('index.html')

# This saves data to the database
@app.route('/log', methods=['POST'])
def save_log():
    data = request.json
    
    if not data or 'type' not in data:
        return jsonify({"error": "Missing event type"}), 400
        
    new_activity = ActivityLog(
        event_type=data.get('type'),
        took_walk=data.get('tookWalk') 
    )
    
    db.session.add(new_activity)
    db.session.commit()
    
    return jsonify({"message": "Activity logged!", "id": new_activity.id}), 201

# This retrieves data for your charts and logs
@app.route('/logs', methods=['GET'])
def get_logs():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.asc()).all()
    
    log_data = []
    for log in logs:
        log_data.append({
            "id": log.id,
            "type": log.event_type,
            "tookWalk": log.took_walk,
            "time": log.timestamp.isoformat() + "Z" 
        })
        
    return jsonify(log_data), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)