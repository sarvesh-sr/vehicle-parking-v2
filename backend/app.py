from flask import Flask, request, jsonify
from flask_jwt_extended import create_access_token, JWTManager, get_jwt_identity, jwt_required
from dotenv import load_dotenv
import os
from pathlib import Path

app = Flask(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent   # repo root
DB_FILE = PROJECT_ROOT / "database" / "parking.db"
DB_FILE.parent.mkdir(parents=True, exist_ok=True)

load_dotenv()
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_FILE}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'secretKey')

jwt = JWTManager(app)

from models import db, User, ParkingLot, ParkingSpot
db.init_app(app)

# AUTHENTICATION API
@app.route('/api/login', methods=['POST'])
def login_user():
    data = request.get_json()
    
    email = data.get('email')
    password = data.get('password')

    user = db.session.scalar(db.select(User).where(User.email == email))

    if user and user.check_password(password):
        access_token = create_access_token(identity=str(user.id))
        return jsonify(access_token=access_token), 200

    return jsonify({"message": "Invalid credentials"}), 401

@app.route('/api/register', methods=['POST'])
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

@app.route("/profile")
@jwt_required()
def profile():
    uid = get_jwt_identity()
    user = db.session.scalar(db.select(User).where(User.id == int(uid)))

    return jsonify({
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'mobile': user.mobile,
        'vehicle_number': user.vehicle_number
    }), 200


# PARKING LOT API
@app.route('/api/parking-lots', methods=['GET'])
def list_parking_lots():
    lots = db.session.scalars(db.select(ParkingLot).where(ParkingLot.is_deleted == False)).all()

    return jsonify([
        {
        'id': lot.id,
        'name': lot.name,
        'location': lot.location,
        'pin_code': lot.pin_code,
        'capacity': lot.capacity,
        'hourly_rate': lot.hourly_rate,
        'is_deleted': lot.is_deleted,
        'created_at': lot.created_at.isoformat(),
        'updated_at': lot.created_at.isoformat()
        } 
        for lot in lots
    ]), 200

@app.route('/api/parking-lots/<int:lot_id>', methods=['GET'])
def get_parking_lot(lot_id):
    lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
    return jsonify({
        'id': lot.id,
        'name': lot.name,
        'location': lot.location,
        'pin_code': lot.pin_code,
        'capacity': lot.capacity,
        'hourly_rate': lot.hourly_rate,
        'is_deleted': lot.is_deleted,
        'created_at': lot.created_at.isoformat(),
        'updated_at': lot.created_at.isoformat()
    }), 200

@app.route('/api/parking-lots', methods=['POST'])
def create_parking_lot():
    data = request.get_json()

    # add a new parking lot
    new_lot = ParkingLot(
        name=data['name'],
        location=data['location'],
        pin_code=data['pin_code'],
        capacity=data['capacity'],
        hourly_rate=data['hourly_rate']
    )
    db.session.add(new_lot)
    db.session.flush()  # get the lot id for creating spots

    for i in range(1, data['capacity']+1):
        spot = ParkingSpot(
            lot_id = new_lot.id,
            spot_number = i,
            status = 0
        )
        db.session.add(spot)

    db.session.commit()
    return jsonify({
        "message": "Parking lot created successfully.", 
        "id": new_lot.id
    }), 201


@app.route('/api/parking-lots/<int:lot_id>', methods=['PATCH'])
def update_parking_lot(lot_id):
    lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))

    data = request.get_json()

    lot.name = data.get('name', lot.name)
    lot.location = data.get('location', lot.location)
    lot.pin_code = data.get('pin_code', lot.pin_code)
    lot.hourly_rate = data.get('hourly_rate', lot.hourly_rate)

    if 'capacity' in data:
        new = data['capacity']
        current = lot.capacity
        if new > current:
            for i in range(current + 1, new + 1):
                spot = ParkingSpot(
                    lot_id=lot.id,
                    spot_number=i,
                    status=0
                )
                db.session.add(spot)
        elif new < current:
            spots_to_remove = lot.parking_spots[new:]
            for spot in spots_to_remove:
                db.session.delete(spot)
        lot.capacity = new

    db.session.commit()
    return jsonify({'message': 'Parking lot updated successfully.'}), 200


@app.route('/api/parking-lots/<int:lot_id>', methods=['DELETE'])
def delete_parking_lot(lot_id):
    lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
    lot.is_deleted = True
    db.session.commit()
    return "", 204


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