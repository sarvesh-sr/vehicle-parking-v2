from flask import Flask, request, jsonify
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

@app.route('/register', methods=['POST'])
def register_user():
    data = request.get_json()

    if db.session.scalar(db.select(User).where(User.email == data['email'])):
        return jsonify({'message': 'User with this email already exists'}), 409

    new_user = User(
        name=data['name'],
        email=data['email'],
        mobile = data['mobile'],
        vehicle_number = data.get('vehicle_number', "")
    )

    new_user.set_password(data['password'])

    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': 'User created successfully'}), 201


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