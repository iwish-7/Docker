import os
import time

import pymysql
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)


def get_conn():
    return pymysql.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        cursorclass=pymysql.cursors.DictCursor,
    )


def init_db():
    for _ in range(30):
        try:
            conn = get_conn()
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS notes ("
                    "id INT AUTO_INCREMENT PRIMARY KEY, "
                    "text VARCHAR(255) NOT NULL, "
                    "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
                )
            conn.commit()
            conn.close()
            return
        except pymysql.err.OperationalError:
            time.sleep(2)
    raise RuntimeError("Database not reachable")


init_db()

PAGE = """
<!doctype html>
<title>Notes</title>
<h1>Notes</h1>
<form method="post" action="/add">
  <input name="text" maxlength="255" required>
  <button>Add</button>
</form>
<ul>
{% for n in notes %}<li>{{ n.text }} <small>({{ n.created_at }})</small></li>{% endfor %}
</ul>
"""


@app.route("/")
def index():
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT text, created_at FROM notes ORDER BY id DESC LIMIT 50")
        notes = cur.fetchall()
    conn.close()
    return render_template_string(PAGE, notes=notes)


@app.route("/add", methods=["POST"])
def add():
    text = request.form.get("text", "").strip()[:255]
    if text:
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO notes (text) VALUES (%s)", (text,))
        conn.commit()
        conn.close()
    return redirect("/")


@app.route("/health")
def health():
    return "ok"
