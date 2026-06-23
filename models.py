from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()

class Meal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    ingredients = db.Column(db.Text, default='')
    cook = db.Column(db.String(100), nullable=False)
    meal_date = db.Column(db.Date, nullable=False, default=date.today)
    created_at = db.Column(db.DateTime, default=db.func.now())

    def __repr__(self):
        return f'<Meal {self.name} by {self.cook} on {self.meal_date}>'
