from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Strip whitespace to prevent accidental trailing spaces issues
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Please fill in all fields.')
            return render_template('login.html')

        # 1. Fetch user securely by username (SQLAlchemy handles parameterization)
        user = User.query.filter_by(username=username).first()

        # 2. Verify password using a secure cryptographic hash check
        if user and check_password_hash(user.password, password):
            # Regenerate session identifier to prevent session fixation attacks
            session.clear()
            
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            return redirect(url_for('task_bp.dashboard'))
        else:
            # Generic error message to prevent username enumeration
            flash('Invalid credentials! Please try again.')

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # 3. Implement Basic Input Validation
        if not username or not password:
            flash('Username and password are required.')
            return redirect(url_for('auth_bp.register'))

        if len(password) < 8:
            flash('Password must be at least 8 characters long.')
            return redirect(url_for('auth_bp.register'))

        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username already exists!')
            return redirect(url_for('auth_bp.register'))

        # 4. Hash password before persisting it to the database
        hashed_password = generate_password_hash(password, method='scrypt')
        
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.')
        return redirect(url_for('auth_bp.login'))

    return render_template('register.html')


@auth_bp.route('/logout')
def logout():
    # 5. Completely clear the session rather than popping specific keys
    session.clear()
    return redirect(url_for('auth_bp.login'))
