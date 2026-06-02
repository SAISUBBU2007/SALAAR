from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
from database import get_db_connection

auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

def get_user_by_id(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return user

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username').strip()
        email = request.form.get('email').strip()
        password = request.form.get('password')
        
        if not username or not email or not password:
            flash('All fields are absolutely required.', 'error')
            return render_template('register.html')
            
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                (username, email, password_hash)
            )
            conn.commit()
            user_id = cursor.lastrowid
            
            # Auto-log in user after successful registration
            session['user_id'] = user_id
            session['username'] = username
            return redirect(url_for('auth.factions'))
        except Exception:
            conn.rollback()
            flash('Username or Email already exists on this battlefield.', 'error')
            return render_template('register.html')
        finally:
            conn.close()
            
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username_or_email = request.form.get('login_input').strip()
        password = request.form.get('password')
        
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ? OR email = ?', 
            (username_or_email, username_or_email)
        ).fetchone()
        conn.close()
        
        if user and bcrypt.check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            
            if not user['faction']:
                return redirect(url_for('auth.factions'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid battle credentials.', 'error')
            return render_template('login.html')
            
    return render_template('login.html')

@auth_bp.route('/guest', methods=['POST'])
def guest_login():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Generate a unique guest identifier sequence
    cursor.execute('SELECT COUNT(*) as cnt FROM users WHERE username LIKE "Guest%"')
    guest_count = cursor.fetchone()['cnt']
    guest_username = f"Guest_{1000 + guest_count}"
    guest_email = f"{guest_username}@salaargame.internal"
    dummy_password = bcrypt.generate_password_hash("guest_pass_2026").decode('utf-8')
    
    cursor.execute(
        'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
        (guest_username, guest_email, dummy_password)
    )
    conn.commit()
    guest_id = cursor.lastrowid
    conn.close()
    
    session['user_id'] = guest_id
    session['username'] = guest_username
    return redirect(url_for('auth.factions'))

@auth_bp.route('/factions', methods=['GET', 'POST'])
def factions():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    conn = get_db_connection()
    
    if request.method == 'POST':
        selected_faction = request.form.get('faction')
        valid_factions = ['Shouryaanga', 'Ghaniyaar', 'Mannar Tribe']
        
        if selected_faction in valid_factions:
            conn.execute('UPDATE users SET faction = ? WHERE id = ?', (selected_faction, session['user_id']))
            conn.commit()
            conn.close()
            return redirect(url_for('dashboard'))
            
    # Gather live group player distributions for the selector UI metrics
    faction_stats = {}
    for fac in ['Shouryaanga', 'Ghaniyaar', 'Mannar Tribe']:
        row = conn.execute('SELECT COUNT(*) as count FROM users WHERE faction = ?', (fac,)).fetchone()
        faction_stats[fac] = row['count']
        
    conn.close()
    return render_template('factions.html', stats=faction_stats)

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))