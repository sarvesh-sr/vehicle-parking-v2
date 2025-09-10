from flask import Flask
from dotenv import load_dotenv
import os

app = Flask(__name__)

load_dotenv()
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'secretKey')


from models import *
db.init_app(app)

@app.route("/")
def home():
    return "hello"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # add admin credentials if not exists
        result = db.session.scalar(db.select(User).where(User.is_admin == True))
        if result is None:
            admin = User(
                name='Admin',
                email=os.getenv('ADMIN_EMAIL', 'admin@vp.com'),
                is_admin=True
            )
            admin.set_password(os.getenv('ADMIN_PASSWORD', 'admin123'))
            db.session.add(admin)
            db.session.commit()
        
        
    app.run(debug=True)