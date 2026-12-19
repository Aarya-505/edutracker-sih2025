from flask import Flask, request, jsonify, session, send_file
from flask_cors import CORS
from functools import wraps
import os
import re

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-only-change-me')  # set SECRET_KEY in production
CORS(app, supports_credentials=True)

# In-memory storage (replace with DB in production)
users = []  # {username, password, role}
activities = []  # {id, username, title, type, issuer, status}

FRONTEND_PATH = os.path.abspath(os.path.dirname(__file__))
SPA_FILE = os.path.join(FRONTEND_PATH, 'index.html')

# Password validation helper
def is_valid_password(password):
    # At least 8 chars, at least 1 uppercase, 1 lowercase, 1 digit, 1 special char
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    if not re.search(r'[^A-Za-z0-9]', password):
        return False
    return True

# Helpers
def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if 'username' not in session:
                return jsonify({'error': 'Unauthorized'}), 401
            if role and session.get('role') != role:
                return jsonify({'error': 'Forbidden'}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    role = data.get('role')

    if not username or not password or not role:
        return jsonify({'error': 'Missing fields'}), 400

    # Username rules: must be a valid email for both roles
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', username):
        return jsonify({'error': 'Username must be a valid email address.'}), 400
    if role not in ('student', 'faculty'):
        return jsonify({'error': 'Role must be "student" or "faculty".'}), 400

    # Password rules
    if not is_valid_password(password):
        return jsonify({'error': 'Password must be at least 8 characters and include uppercase, lowercase, digit, and special character.'}), 400

    if any(u['username'] == username for u in users):
        return jsonify({'error': 'User already exists'}), 409

    users.append({'username': username, 'password': password, 'role': role})
    session['username'] = username
    session['role'] = role
    return jsonify({'msg': 'Registration successful', 'role': role})

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    # Email validation for login as well
    if not username or not password:
        return jsonify({'error': 'Missing fields'}), 400
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', username):
        return jsonify({'error': 'Email must be a valid email address.'}), 400
    user = next((u for u in users if u['username'] == username and u['password'] == password), None)
    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401
    session['username'] = user['username']
    session['role'] = user['role']
    return jsonify({'msg': 'Login successful', 'role': user['role']})

@app.route('/logout', methods=['POST'])
@login_required()
def logout():
    session.clear()
    return jsonify({'msg': 'Logged out'})

@app.route('/upload', methods=['POST'])
@login_required('student')
def upload_activity():
    data = request.get_json()
    title = data.get('title')
    type_ = data.get('type')
    issuer = data.get('issuer')
    if not title or not type_:
        return jsonify({'error': 'Missing fields'}), 400
    activity = {
        'id': len(activities) + 1,
        'username': session['username'],
        'title': title,
        'type': type_,
        'issuer': issuer,
        'status': 'pending'
    }
    activities.append(activity)
    return jsonify({'msg': 'Activity uploaded and pending approval'})

@app.route('/activities', methods=['GET'])
@login_required('student')
def get_activities():
    user_acts = [a for a in activities if a['username'] == session['username']]
    return jsonify({'activities': user_acts})

@app.route('/pending', methods=['GET'])
@login_required('faculty')
def get_pending():
    pending_acts = [a for a in activities if a['status'] == 'pending']
    return jsonify({'pending': pending_acts})

@app.route('/approve', methods=['POST'])
@login_required('faculty')
def approve():
    data = request.get_json()
    act_id = data.get('id')
    for a in activities:
        if a['id'] == act_id:
            a['status'] = 'approved'
            return jsonify({'msg': 'Activity approved'})
    return jsonify({'error': 'Activity not found'}), 404

@app.route('/reject', methods=['POST'])
@login_required('faculty')
def reject():
    data = request.get_json()
    act_id = data.get('id')
    for a in activities:
        if a['id'] == act_id:
            a['status'] = 'rejected'
            return jsonify({'msg': 'Activity rejected'})
    return jsonify({'error': 'Activity not found'}), 404

@app.route('/student-dashboard', methods=['GET'])
@login_required('student')
def student_dashboard():
    user_acts = [a for a in activities if a['username'] == session['username']]
    return jsonify({'activities': user_acts})

@app.route('/faculty-dashboard', methods=['GET'])
@login_required('faculty')
def faculty_dashboard():
    pending_acts = [a for a in activities if a['status'] == 'pending']
    return jsonify({'pending': pending_acts})

@app.route('/')
@app.route('/home')
@app.route('/login')
@app.route('/track')
@app.route('/verify')
@app.route('/download')
@app.route('/analytics')
@app.route('/documentation')
@app.route('/privacy')
def serve_spa():
    return send_file(SPA_FILE)

# Catch-all for any other frontend route (SPA fallback)
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
def catch_all(path):
    if request.method == 'GET' and not path.startswith(('api', 'static')):
        return send_file(SPA_FILE)
    # For non-GET or unknown API routes, return JSON error
    return jsonify({'error': 'Not found'}), 404

if __name__ == '__main__':
    app.run(debug=True)
