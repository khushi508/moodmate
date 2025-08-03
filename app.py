from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime
import random

app = Flask(__name__)
app.secret_key = 'moodmate_secret_key'

def get_db():
    conn = sqlite3.connect('moodmate.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    return redirect('/login')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['username']
        email = request.form['email']
        password = request.form['password']
        conn = get_db()
        try:
            conn.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                         (name, email, password))
            conn.commit()
            return redirect('/login')
        except:
            return render_template('signup.html', error="🚫 Email already registered!")
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=? AND password=?", 
                            (email, password)).fetchone()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect('/dashboard')
        else:
            return render_template('login.html', error="❌ Incorrect credentials. Try again, sunshine!")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    return render_template('dashboard.html', username=session['username'])

@app.route('/result', methods=['POST'])
def result():
    mood = request.form['mood']
    user_id = session['user_id']
    username = session['username']
    date = datetime.now().strftime('%Y-%m-%d')

    conn = get_db()
    conn.execute("INSERT INTO moods (user_id, mood, date) VALUES (?, ?, ?)",
                 (user_id, mood, date))
    conn.commit()

    # 🎯 Mood-based responses
    mood_data = {
        'Happy': {
            'quote': [
                "Keep shining, sunshine! 🌞",
                "Your joy is contagious. Spread it! 💫"
            ],
            'music': [
                'https://www.youtube.com/embed/3tmd-ClpJxA',  # Happy - Pharrell
                'https://www.youtube.com/embed/fLexgOxsZu0'   # Uptown Funk
            ],
            'task': [
                "Dance for 5 minutes 💃",
                "Message your bestie and make her day 💌"
            ],
            'desc': "You're glowing today! Let's amplify that energy ✨"
        },
        'Sad': {
            'quote': [
                "It’s okay to feel this way. You’re doing your best 💖",
                "Tears are just rain for your soul to grow 🌧️"
            ],
            'music': [
                'https://www.youtube.com/embed/hLQl3WQQoQ0',  # Adele - Someone Like You
                'https://www.youtube.com/embed/YQHsXMglC9A'   # Adele - Hello
            ],
            'task': [
                "Write your feelings in a journal 🖋️",
                "Cuddle with your pillow and breathe 🤗"
            ],
            'desc': "Hug incoming! You're stronger than you think. 🌸"
        },
        'Stressed': {
            'quote': [
                "Breathe in confidence, breathe out doubt 💆‍♀️",
                "You are calm, capable, and collected 💗"
            ],
            'music': [
                'https://www.youtube.com/embed/2Vv-BfVoq4g',  # Ed Sheeran - Perfect
                'https://www.youtube.com/embed/DyDfgMOUjCI'   # Billie Eilish - lovely
            ],
            'task': [
                "Stretch for 5 minutes 🧘‍♀️",
                "Grab some water and hydrate 💧"
            ],
            'desc': "Life's a wave — ride it like a queen 👑"
        },
        'Bored': {
            'quote': [
                "Adventure starts with boredom. Do something fun! 🦄",
                "Boredom is a canvas — paint it with joy 🎨"
            ],
            'music': [
                'https://www.youtube.com/embed/LsoLEjrDogU',  # Shakira - Try Everything
                'https://www.youtube.com/embed/NGLxoKOvzu4'   # Alessia Cara - Scars To Your Beautiful
            ],
            'task': [
                "Try a 5-min YouTube workout! 💪",
                "Sketch or doodle anything 🎀"
            ],
            'desc': "You’re one click away from fabulous. ✨"
        }
    }

    chosen = mood_data[mood]
    quote = random.choice(chosen['quote'])
    music = random.choice(chosen['music'])
    task = random.choice(chosen['task'])
    desc = chosen['desc']

    return render_template('result.html', mood=mood, quote=quote, music_link=music,
                           task=task, username=username, desc=desc)

@app.route('/charts')
def charts():
    conn = sqlite3.connect('moodmate.db')
    c = conn.cursor()
    c.execute("SELECT mood, COUNT(*) FROM tasks GROUP BY mood")
    data = c.fetchall()
    moods = [row[0] for row in data]
    counts = [row[1] for row in data]
    conn.close()
    return render_template("charts.html", moods=moods, counts=counts)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)
