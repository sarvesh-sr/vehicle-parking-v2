from flask import Flask
# from flask_cors import CORS
from dotenv import load_dotenv
import os
from pathlib import Path

from extensions import db, jwt, cors, cache
from resources import api_bp
from models import User

def create_app():
    app = Flask(__name__)

    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    DB_FILE = PROJECT_ROOT / "database" / "parking.db"
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    load_dotenv()
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_FILE}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'secretKey')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    
    # Redis Cache Configuration
    app.config['CACHE_TYPE'] = 'redis'
    app.config['CACHE_REDIS_HOST'] = os.getenv('REDIS_HOST', '127.0.0.1')
    app.config['CACHE_REDIS_PORT'] = int(os.getenv('REDIS_PORT', 6379))
    app.config['CACHE_REDIS_DB'] = int(os.getenv('REDIS_DB', 0))
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300  # 5 minutes default

    db.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)
    
    # Initialize CORS
    cors.init_app(app, resources={r"/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}})

    app.register_blueprint(api_bp, url_prefix='/api')

    return app

if __name__ == '__main__':
    app = create_app()

    with app.app_context():
        db.create_all()

        result = db.session.scalar(db.select(User).where(User.is_admin == True))
        if result is None:
            print("Creating Admin User...")
            admin = User(
                name='Admin',
                email=os.getenv('ADMIN_EMAIL', 'admin@vp.com'),
                is_admin=True
            )
            admin.set_password(os.getenv('ADMIN_PASSWORD', 'admin123'))
            db.session.add(admin)
            db.session.commit()
        
    app.run(debug=True)