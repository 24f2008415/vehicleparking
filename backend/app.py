from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import JWTManager, jwt_required, create_access_token
from models import db, User
from flask_cors import CORS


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

# ==================================================
# 3. ADMIN LOGIN API
# ==================================================

# Frontend sends username and password using POST request
@app.route('/api/login', methods=['POST'])
def login():

    # Read JSON data sent by frontend/Postman
    data = request.get_json()

    # Find user in database using username
    user = User.query.filter_by(username=data.get('username')).first()

    # Check if user exists, password is correct and role is admin
    if user and check_password_hash(user.password, data.get('password')):

        # Create JWT token after successful login
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'role': user.role}
        )

        # Send token back to frontend
        return jsonify({
            'message': 'Login successful',
            'status': 'success',
            'access_token': access_token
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
    # to get the data : i have to take get_json() from request library
    data = request.get_json() 
    if not data:
        return jsonify({
            'message' : 'No input data provided',
            'status': 'error'
        })
    if request.method == 'POST' and data:
        print(data)
        user = User.query.filter_by(username=data['username']).first()
        if user: 
            return jsonify({
                'message' : 'User already exists',
                'status': 'error' 
            })

        new_user = User(username=data['username'], email=data['email'], password=generate_password_hash(data['password']), role=data['role'])
        db.session.add(new_user) 
        db.session.commit()
        return jsonify({
            'message': 'User registered successfully', 
            'status': 'working'
        })

    

# ==================================================
# 4. PROTECTED API
# ==================================================

# JWT token is required to access this API
@app.route('/api/data', methods=['GET'])
@jwt_required()
def get_data():

    # This code executes only after token validation succeeds
    data = {
        'message': 'Hello world',
        'status': 'success'
    }

    # Return data to frontend as JSON
    return jsonify(data)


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