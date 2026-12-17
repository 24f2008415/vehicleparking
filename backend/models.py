from flask_sqlalchemy import SQLAlchemy 

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True) # a table will not run or give error unless and until you dont specify primary key, means every table has its primary key
    username = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=False) 
    password = db.Column(db.String(120), nullable=False) 
    role = db.Column(db.String(20), nullable=False, default='user')
    status = db.Column(db.String(20), nullable=False, default='active')


    reservations = db.relationship('Reservation', backref='user', lazy=True)





class ParkingLot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False) 
    city = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    total_spots = db.Column(db.Integer, nullable=False)
    is_deleted = db.Column(db.Boolean, default=False) 
    price = db.Column(db.Float, nullable=False)


    parking_spots = db.relationship('ParkingSpot', backref='parking_lot', lazy=True)

class ParkingSpot(db.Model):
    id = db.Column(db.Integer, primary_key=True) 
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    status = db.Column(db.String(100), default='available', nullable=False) # available, occupied, reserved


    reservations = db.relationship('Reservation', backref='parking_spot', lazy=True)



class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)   # backref.id pattern
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False) 
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False) 
    end_time = db.Column(db.DateTime, nullable=False) 
    cost = db.Column(db.Float, nullable=False) 
    vehicle_number = db.Column(db.String(20), nullable=False) 
    status = db.Column(db.String(20), nullable=False, default='active') # active, completed, cancelled

    


