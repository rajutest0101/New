from flask import Flask, request, render_template, redirect
from markupsafe import Markup

import sqlite3
import os

app = Flask(__name__)

@app.route('/')
def home():
    return '''
    <h1>Welcome!</h1>
    <p><a href="/login">Login</a> | <a href="/signup">Sign Up</a></p>
    <p>Test XSS: <a href="/comment">Comment Page</a></p>
    <p>Dangerous Admin: <a href="/admin">Admin RCE</a></p>
    '''

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        try:
            conn = sqlite3.connect('test.db')
            c = conn.cursor()
            # SQL Injection Vulnerability
            query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
            c.execute(query)
            user = c.fetchone()
            if user:
                return f"<h2>Login successful. Welcome, {username}!</h2>"
            else:
                error = "Invalid credentials."
        except Exception as e:
            error = f"SQL Error: {e}"
    return render_template('login.html', error=error)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        try:
            conn = sqlite3.connect('test.db')
            c = conn.cursor()
            # No input validation, duplicate check, or password security
            query = f"INSERT INTO users (username, password) VALUES ('{username}', '{password}')"
            c.execute(query)
            conn.commit()
            return redirect('/login')
        except Exception as e:
            error = f"Signup error: {e}"
    return render_template('signup.html', error=error)

@app.route('/comment', methods=['GET', 'POST'])
def comment():
    message = ''
    if request.method == 'POST':
        comment = request.form['comment']
        # XSS Vulnerability: Echoes input directly, unescaped!
        message = f"Comment received: {comment}"
        # Save to text file for persistence (also insecure practice)
        with open('comments.txt', 'a') as f:
            f.write(comment + '\n')
        return render_template('comment.html', message=Markup(message))
    return render_template('comment.html', message=Markup(message))

@app.route('/admin', methods=['GET', 'POST'])
def admin_rce():
    output = ""
    if request.method == 'POST':
        cmd = request.form['cmd']
        try:
            # Remote Code Execution Vulnerability
            result = os.popen(cmd).read()
            output = f"Output:<pre>{result}</pre>"
        except Exception as e:
            output = f"RCE Error: {e}"
    return render_template('admin.html', output=output)

if __name__ == '__main__':
    app.run(debug=True)
