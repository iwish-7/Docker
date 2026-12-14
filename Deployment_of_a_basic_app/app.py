from flask import Flask, jsonify
import mysql.connector
import os
import time

app = Flask(__name__)

def get_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "db"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", "yourpassword"),
        database=os.environ.get("DB_NAME", "testdb")
    )

def wait_for_db():
    for _ in range(10):
        try:
            conn = get_connection()
            conn.close()
            return
        except mysql.connector.Error:
            time.sleep(3)

@app.route('/')
def home():
    return jsonify({"status": "Flask is running"})

@app.route('/users', methods=['GET'])
def get_users():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(users)

if __name__ == '__main__':
    wait_for_db()
    app.run(host='0.0.0.0', port=5000, debug=True)