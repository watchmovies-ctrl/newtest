from flask import Flask, render_template, request, redirect, url_for, session, flash
from database.db_manager import init_firebase
import os

app = Flask(__name__)
app.secret_key = "hackathon-secret-key-123"

# Initialize DB (Even if it fails, app continues)
db = init_firebase()

@app.route('/')
def index():
    # If already logged in, go to dashboard
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    # Handle the Form Submission
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        print(f"Login Attempt: {username} / {password}") # Debug Log

        # HARDCODED CHECK
        if username == "admin" and password == "admin123":
            session['user'] = username
            session.permanent = True
            print("Login Success! Redirecting...")
            return redirect(url_for('dashboard'))
        else:
            print("Login Failed!")
            flash("Invalid credentials")
            return render_template('login.html', error="Invalid User/Pass")

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    # Security Check
    if 'user' not in session:
        return redirect(url_for('login'))

    machines = []
    if db:
        try:
            machines_ref = db.collection('machines').stream()
            for doc in machines_ref:
                machines.append(doc.to_dict())
        except Exception as e:
            print(f"DB Error: {e}")
            # If DB fails, show empty list, don't crash
            pass
            
    return render_template('dashboard.html', machines=machines)

if __name__ == '__main__':
    app.run(debug=True)
