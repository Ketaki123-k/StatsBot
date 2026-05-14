from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import pandas as pd
from fuzzywuzzy import process
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

TOPICS_PATH = r"C:\Users\ketak\Downloads\statistics_data.xlsx"
USERS_PATH = r"C:\Users\ketak\OneDrive\Documents\users.xlsx"

df = pd.read_excel(TOPICS_PATH)
topics = df['Topic'].tolist()

# Helper function to fetch topic
def fetch_topic_info(query):
    match, score = process.extractOne(query, topics)
    if score > 70:
        row = df[df['Topic'] == match].iloc[0]
        return {
            'topic': match,
            'definition': row['Definition'],
            'example': row['Example'],
            'video': row['VideoLink'],
            'book': row['BookLink']
        }
    return None

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        student_id = request.form['student_id']
        password = request.form['password']

        if os.path.exists(USERS_PATH):
            users_df = pd.read_excel(USERS_PATH)
        else:
            users_df = pd.DataFrame(columns=["Student_ID", "Password"])

        if student_id in users_df['Student_ID'].values:
            return render_template('signup.html', error="Student ID already exists.")

        new_user = pd.DataFrame([[student_id, password]], columns=["Student_ID", "Password"])
        updated_df = pd.concat([users_df, new_user], ignore_index=True)
        updated_df.to_excel(USERS_PATH, index=False)

        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        student_id = request.form['student_id']
        password = request.form['password']

        users_df = pd.read_excel(USERS_PATH)
        user_row = users_df[(users_df['Student_ID'] == student_id) & (users_df['Password'] == password)]

        if not user_row.empty:
            session['user'] = student_id
            session['visited'] = []
            return redirect(url_for('chat'))
        else:
            return render_template('login.html', error="Invalid ID or Password.")

    return render_template('login.html')

@app.route('/chat')
def chat():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('chat.html', visited=session.get('visited', []))

@app.route('/get_topic', methods=['POST'])
def get_topic():
    query = request.form['query']
    result = fetch_topic_info(query)
    if result:
        if result['topic'] not in session['visited']:
            session['visited'].append(result['topic'])
        return jsonify(result)
    return jsonify({'error': 'Error fetching definition.'})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
