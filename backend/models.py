from flask_sqlalchemy import SQLAlchemy 

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True) # a table will not run or give error unless and until you dont specify primary key, means every table has its primary key
    username = db.Column(db.String(50))
    email = db.Column(db.String(120)) 
    password = db.Column(db.String(120)) 
    role = db.Column(db.String(20), nullable=False, default='User')