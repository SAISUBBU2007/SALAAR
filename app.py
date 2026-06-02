from flask import Flask, render_template, redirect, url_for, session, request

app = Flask(__name__)
app.secret_key = 'salaar_strategic_encryption_key_matrix'

DEFAULT_USER = {
    'username': 'SALAAR_COMMANDER',
    'faction': 'IRON CLAN',
    'level': 14,
    'xp': 650,
    'throne_points': 2450,
    'coins': 12000,
    'gems': 340
}

@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username_input = request.form.get('username', 'SALAAR_COMMANDER')
        user_session = DEFAULT_USER.copy()
        user_session['username'] = username_input
        session['user'] = user_session
        return redirect(url_for('dashboard'))
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', user=session['user'])

@app.route('/cards-inventory')
def cards_inventory():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('cards.html', user=session['user'])

@app.route('/deck-forge')
def deck_forge():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('deck.html', user=session['user'])

@app.route('/battle-arena')
def battle_arena():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('arena.html', user=session['user'])

# NEW MULTIPLAYER HUB ROUTE
@app.route('/multiplayer')
def multiplayer():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('multiplayer.html', user=session['user'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(port=5500, debug=True)