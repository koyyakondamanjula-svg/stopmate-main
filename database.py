import os
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class AlertLog(db.Model):
    __tablename__ = 'alert_logs'
    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.String(50), nullable=False) # 'STATIONARY' or 'DESTINATION'
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

def init_db(app):
    # Support SQLite fallback if MySQL is not available
    db_uri = os.environ.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///stopmate.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    
    with app.app_context():
        try:
            db.create_all()
            print(f"Database connected successfully using {db_uri}.")
        except Exception as e:
            print(f"Database initialization note: {e}")

