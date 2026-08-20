import os
from flask import Flask, send_from_directory, request, jsonify
from flask_socketio import SocketIO, emit
from database import init_db, db, AlertLog

app = Flask(__name__, static_folder='static', static_url_path='')
app.config['SECRET_KEY'] = 'stopmate_secret_123!'
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize database
init_db(app)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/log_alert', methods=['POST'])
def log_alert():
    data = request.json
    try:
        new_alert = AlertLog(
            alert_type=data.get('type'),
            latitude=data.get('lat'),
            longitude=data.get('lng')
        )
        db.session.add(new_alert)
        db.session.commit()
        return jsonify({"status": "success"}), 200
    except Exception as e:
        print(f"Error logging alert: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    try:
        alerts = AlertLog.query.order_by(AlertLog.timestamp.desc()).limit(20).all()
        return jsonify({
            "status": "success",
            "alerts": [{
                "id": a.id,
                "type": a.alert_type,
                "latitude": a.latitude,
                "longitude": a.longitude,
                "timestamp": a.timestamp.isoformat() if a.timestamp else None
            } for a in alerts]
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('location_update')
def handle_location(data):
    # Broadcast location to other connected clients (if we wanted a central dashboard)
    emit('bus_location', data, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000, host='0.0.0.0', allow_unsafe_werkzeug=True)
