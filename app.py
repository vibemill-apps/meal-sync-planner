import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from models import db, Meal
from datetime import date, datetime, timedelta
import re

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mealplanner.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()

def get_week_range(dt=None):
    """Return (start_date, end_date) for the ISO week containing dt."""
    if dt is None:
        dt = date.today()
    start = dt - timedelta(days=dt.weekday())
    end = start + timedelta(days=6)
    return start, end

def parse_date(s):
    """Parse YYYY-MM-DD string to date."""
    return datetime.strptime(s, '%Y-%m-%d').date()

def consolidate_ingredients(meals):
    """Return a sorted list of unique ingredient strings from a list of Meal objects."""
    seen = set()
    for meal in meals:
        if meal.ingredients:
            parts = [p.strip().lower() for p in meal.ingredients.split(',') if p.strip()]
            for p in parts:
                seen.add(p)
    return sorted(seen)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        if username:
            session['username'] = username
            flash('Logged in as ' + username, 'success')
            return redirect(url_for('index'))
        else:
            flash('Please enter a username.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    filter_mode = request.args.get('filter', 'this_week')
    today = date.today()
    if filter_mode == 'this_week':
        start, end = get_week_range(today)
        meals = Meal.query.filter(Meal.meal_date >= start, Meal.meal_date <= end).order_by(Meal.meal_date).all()
    elif filter_mode == 'next_week':
        next_monday = today + timedelta(days=7 - today.weekday())
        start, end = get_week_range(next_monday)
        meals = Meal.query.filter(Meal.meal_date >= start, Meal.meal_date <= end).order_by(Meal.meal_date).all()
    else:
        meals = Meal.query.order_by(Meal.meal_date).all()
    return render_template('index.html', meals=meals, filter_mode=filter_mode, current_user=session['username'])

@app.route('/add_meal', methods=['POST'])
def add_meal():
    if 'username' not in session:
        return redirect(url_for('login'))
    name = request.form.get('name', '').strip()
    ingredients = request.form.get('ingredients', '').strip()
    cook = request.form.get('cook', '').strip() or session['username']
    meal_date_str = request.form.get('meal_date', '').strip()
    if not name or not meal_date_str:
        flash('Meal name and date are required.', 'danger')
        return redirect(url_for('index'))
    try:
        meal_date = parse_date(meal_date_str)
    except ValueError:
        flash('Invalid date format.', 'danger')
        return redirect(url_for('index'))
    meal = Meal(name=name, ingredients=ingredients, cook=cook, meal_date=meal_date)
    db.session.add(meal)
    db.session.commit()
    flash('Meal added!', 'success')
    return redirect(url_for('index'))

@app.route('/edit_meal/<int:meal_id>', methods=['GET', 'POST'])
def edit_meal(meal_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    meal = Meal.query.get_or_404(meal_id)
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        ingredients = request.form.get('ingredients', '').strip()
        cook = request.form.get('cook', '').strip() or session['username']
        meal_date_str = request.form.get('meal_date', '').strip()
        if not name or not meal_date_str:
            flash('Meal name and date are required.', 'danger')
            return render_template('edit_meal.html', meal=meal)
        try:
            meal_date = parse_date(meal_date_str)
        except ValueError:
            flash('Invalid date.', 'danger')
            return render_template('edit_meal.html', meal=meal)
        meal.name = name
        meal.ingredients = ingredients
        meal.cook = cook
        meal.meal_date = meal_date
        db.session.commit()
        flash('Meal updated!', 'success')
        return redirect(url_for('index'))
    return render_template('edit_meal.html', meal=meal)

@app.route('/delete_meal/<int:meal_id>', methods=['POST'])
def delete_meal(meal_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    meal = Meal.query.get_or_404(meal_id)
    db.session.delete(meal)
    db.session.commit()
    flash('Meal deleted.', 'info')
    return redirect(url_for('index'))

@app.route('/grocery')
def grocery():
    if 'username' not in session:
        return redirect(url_for('login'))
    # Get all meals (or filter by upcoming week?) We'll show all for now.
    meals = Meal.query.order_by(Meal.meal_date).all()
    ingredients = consolidate_ingredients(meals)
    return render_template('grocery.html', ingredients=ingredients, meals=meals)

if __name__ == '__main__':
    app.run(debug=True)
# trying
# trying
# not sure why
