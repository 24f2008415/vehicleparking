from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt, get_jwt_identity
from models import db, User, ParkingLot, ParkingSpot, Reservation
from flask_cors import CORS
from flask_caching import Cache


# ==================================================
# 1. CREATE FLASK APP
# ==================================================

app = Flask(__name__)


# ==================================================
# 2. CONFIGURATION
# ==================================================

# JWT secret key used to sign and verify tokens
app.config['JWT_SECRET_KEY'] = 'your_secret_key'

# Connect JWT with Flask
jwt = JWTManager(app)

# Connect SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'

# Connect SQLAlchemy with Flask app
db.init_app(app)


CORS(app)
app.config['CACHE_TYPE'] = 'RedisCache' # which cache ?
app.config['CACHE_REDIS_URL'] = 'redis://localhost:6379/0' # there are 16 parts of redis , we are using 0th part

cache = Cache(app)

# ==================================================
# 3. ADMIN LOGIN API
# ==================================================

# Frontend sends username and password using POST request
@app.route('/api/login', methods=['POST'])
def login():

    # Read JSON data sent by frontend/Postman
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'message': 'No input data provided', 'status': 'error'}), 400

    username = data.get('username')
    password = data.get('password', '')

    # Find user in database using username
    user = User.query.filter_by(username=username).first()

    # Check if user exists, is active, and password is correct
    if user and user.status == 'active' and check_password_hash(user.password, password):

        # Create JWT token after successful login
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'role': user.role}
        )

        # Send token back to frontend
        return jsonify({
            'message': 'Login successful',
            'status': 'success',
            'access_token': access_token,
            'role': user.role,
            'username': user.username
        }), 200

    # If credentials are incorrect, send error response
    return jsonify({
        'message': 'Invalid credentials',
        'status': 'error'
    }), 401

# ==================================================
# 5. Register API
# ==================================================
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({
            'message': 'No input data provided',
            'status': 'error'
        }), 400

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({
            'message': 'username, email, and password are required',
            'status': 'error'
        }), 400

    if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
        return jsonify({
            'message': 'User already exists',
            'status': 'error'
        }), 409

    new_user = User(
        username=username,
        email=email,
        password=generate_password_hash(password),
        role='user'
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({
        'message': 'User registered successfully',
        'status': 'success'
    }), 201

# ==================================================
#  CREATE parking lot for admin
# ==================================================
@app.route('/api/create_parking_lot', methods=['POST'])
@jwt_required()
def create_parking_lot():

    role = get_jwt().get('role')

    if role != 'admin':
        return jsonify({
            'message': 'Not Authorized',
            'status': 403
        }), 403

    parking_lot_data = request.get_json()

    if parking_lot_data:
        new_parking_lot = ParkingLot(
            name=parking_lot_data['name'],
            city=parking_lot_data['city'],
            location=parking_lot_data['location'],
            total_spots=parking_lot_data['total_spots'],
            price=parking_lot_data['price']
        )

        db.session.add(new_parking_lot)
        db.session.commit()

        for i in range(parking_lot_data['total_spots']):
            new_parking_spot = ParkingSpot(lot_id = new_parking_lot.id) 
            db.session.add(new_parking_spot)
        db.session.commit()
        

        return jsonify({
            'message': 'Parking lot created successfully',
            'status': 201
        }), 201

 
# ==================================================
#  Update parking lot for admin
# ==================================================

@app.route('/api/update_parking_lot/<int:lot_id>', methods=['PUT'])
@jwt_required()
def update_parking_lot(lot_id):

    role = get_jwt().get('role')

    if role != 'admin':
        return jsonify({
            'message': 'Not Authorized',
            'status': 'error'
        }), 403

    parking_lot = ParkingLot.query.get_or_404(lot_id)

    data = request.get_json()

    if not data:
        return jsonify({
            'message': 'No data provided',
            'status': 'error'
        }), 400

    # Calculate additional spots BEFORE updating
    old_total_spots = parking_lot.total_spots
    new_total_spots = data.get('total_spots', old_total_spots)

    new_spots_count = max(0, new_total_spots - old_total_spots)

    # Update parking lot details
    parking_lot.name = data.get('name', parking_lot.name)
    parking_lot.city = data.get('city', parking_lot.city)
    parking_lot.location = data.get('location', parking_lot.location)
    parking_lot.total_spots = new_total_spots
    parking_lot.price = data.get('price', parking_lot.price)

    # Create additional parking spots
    for i in range(new_spots_count):
        new_parking_spot = ParkingSpot(lot_id=parking_lot.id)
        db.session.add(new_parking_spot)

    db.session.commit()

    return jsonify({
        'message': 'Parking lot updated successfully',
        'status': 'success'
    }), 200


# ==================================================
# Read parking lots for admin
# ==================================================

@app.route('/api/admin/parking_lots', methods=['GET'])
@jwt_required()
@cache.cached(timeout=10)
def get_parking_lots():

    role = get_jwt().get('role')

    if role != "admin":
        return jsonify({
            'message': 'Not Authorized',
            'status': 'error'
        }), 403

    # parking_lots = ParkingLot.query.filter_by(is_deleted=False).all()
    parking_lots = ParkingLot.query.all()

    parking_lots_data = []

    for lot in parking_lots:
        parking_lots_data.append({
            'id': lot.id,
            'name': lot.name,
            'city': lot.city,
            'location': lot.location,
            'total_spots': lot.total_spots,
            'price': lot.price, 
            "is_deleted": lot.is_deleted
        })

    return jsonify({
        'parking_lots': parking_lots_data,
        'status': 'success'
    }), 200


from datetime import datetime

@app.route('/api/user_reservation', methods=['POST'])
@jwt_required()
def create_reservation():

    user_id = get_jwt_identity()

    data = request.get_json()

    if not data:
        return jsonify({
            'message': 'No data provided',
            'status': 'error'
        }), 400

    parkinglot_id = data.get('parkinglot_id')
    vehicle_number = data.get('vehicle_number')
    start_time_str = data.get('start_time')
    end_time_str = data.get('end_time')

    try:
        start_time = datetime.strptime(
            start_time_str, '%Y-%m-%dT%H:%M'
        )

        end_time = datetime.strptime(
            end_time_str, '%Y-%m-%dT%H:%M'
        )
    except (ValueError, TypeError):
        return jsonify({
            'message': 'Invalid date format',
            'status': 'error'
        }), 400

    if end_time <= start_time:
        return jsonify({
            'message': 'Invalid reservation time',
            'status': 'error'
        }), 400

    parking_lot = ParkingLot.query.get(parkinglot_id)

    if not parking_lot:
        return jsonify({
            'message': 'Parking lot not found',
            'status': 'error'
        }), 404

    cost = parking_lot.price * (
        (end_time - start_time).total_seconds() / 3600
    )

    spot = ParkingSpot.query.filter_by(
        lot_id=parkinglot_id,
        status='available'
    ).first()

    if not spot:
        return jsonify({
            'message': 'No available parking spots',
            'status': 'error'
        }), 404

    reservation = Reservation(
        spot_id=spot.id,
        user_id=user_id,
        start_time=start_time,
        end_time=end_time,
        cost=cost,
        vehicle_number=vehicle_number
    )

    spot.status = 'reserved'

    db.session.add(reservation)
    db.session.commit()

    return jsonify({
        'message': 'Reservation Created Successfully',
        'status': 'success',
        'reservation_id': reservation.id,
        'cost': cost
    }), 201




# ==================================================
# 4. PROTECTED API
# ==================================================

# JWT token is required to access this API
@app.route('/api/data', methods=['GET'])
@jwt_required()
def get_user_data():
    role = get_jwt().get('role') 
    if role != 'admin':
        return jsonify({
            'message': 'Not Authorized', 
            'status': 'error'
        }), 401
    user_data = User.query.all() 
    data = [] 
    for user in user_data:
        data.append({
            'id': user.id, 
            'username': user.username, 
            'email': user.email, 
            'role': user.role, 
            'status': user.status
        })

        return jsonify(data), 200


# ==================================================
# 5. APP STARTUP
# ==================================================

if __name__ == '__main__':

    # Database operations require Flask application context
    with app.app_context():

        # Create database tables if they don't exist
        db.create_all()

        # Check if admin already exists in database
        if not User.query.filter_by(role='admin').first():

            # Create default admin with hashed password
            admin_user = User(
                username='admin',
                email='admin@gmail.com',
                password=generate_password_hash('admin123'),
                role='admin'
            )

            # Add admin to database session
            db.session.add(admin_user)

            # Save admin permanently in database
            db.session.commit()

    # Start Flask development server
    app.run(debug=True)