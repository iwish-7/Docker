import os
import time

import pymysql
from flask import Flask, redirect, render_template_string, request, url_for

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
        conn = None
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
            return
        except pymysql.err.OperationalError:
            time.sleep(2)
        finally:
            if conn is not None:
                conn.close()
    raise RuntimeError("Database not reachable")


init_db()

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f4f1e9">
  <meta name="description" content="A quiet, simple place to keep your short notes.">
  <title>Your Notes — A quiet place for thoughts</title>
  <style>
    :root {
      color-scheme: light;
      --paper: #f4f1e9;
      --paper-deep: #ece7dc;
      --card: #fffefa;
      --ink: #242923;
      --muted: #77796f;
      --line: #e5e0d5;
      --accent: #65745a;
      --accent-dark: #4d5b43;
      --accent-soft: #e9ede4;
      --shadow: 0 18px 50px rgba(45, 43, 34, .07);
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      background:
        radial-gradient(ellipse at 12% 0%, rgba(221, 215, 198, .42), transparent 32rem),
        var(--paper);
      color: var(--ink);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    .page-shell {
      width: min(100% - 40px, 1000px);
      margin: 0 auto;
      padding: 34px 0 72px;
    }

    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 27px;
      border-bottom: 1px solid rgba(103, 105, 91, .18);
    }

    .brand {
      display: inline-flex;
      align-items: center;
      gap: 11px;
      color: var(--ink);
      text-decoration: none;
    }

    .brand-mark {
      display: grid;
      width: 34px;
      height: 34px;
      place-items: center;
      border: 1px solid #c8cdbf;
      border-radius: 50%;
      color: var(--accent-dark);
      font-family: Georgia, "Times New Roman", serif;
      font-size: 21px;
      font-weight: 700;
      line-height: 1;
    }

    .brand-name {
      font-family: Georgia, "Times New Roman", serif;
      font-size: 19px;
      font-weight: 700;
      letter-spacing: -.035em;
    }

    .top-note {
      color: var(--muted);
      font-size: 10px;
      font-weight: 700;
      letter-spacing: .16em;
      text-transform: uppercase;
    }

    .intro {
      max-width: 720px;
      padding: 66px 0 35px;
    }

    .eyebrow {
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 0 0 17px;
      color: var(--accent-dark);
      font-size: 10px;
      font-weight: 750;
      letter-spacing: .19em;
      text-transform: uppercase;
    }

    .eyebrow::before {
      width: 25px;
      height: 1px;
      background: var(--accent);
      content: "";
    }

    h1 {
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(43px, 7vw, 69px);
      font-weight: 400;
      letter-spacing: -.065em;
      line-height: .99;
    }

    h1 em {
      color: var(--accent);
      font-weight: 400;
    }

    .intro-copy {
      margin: 19px 0 0;
      color: var(--muted);
      font-family: Georgia, "Times New Roman", serif;
      font-size: 17px;
      line-height: 1.55;
    }

    .composer {
      position: relative;
      padding: 21px;
      border: 1px solid #e4dfd3;
      border-radius: 13px;
      background: rgba(255, 254, 250, .88);
      box-shadow: var(--shadow);
    }

    .composer-label {
      display: block;
      margin: 0 0 12px 2px;
      color: #62675d;
      font-size: 11px;
      font-weight: 750;
      letter-spacing: .13em;
      text-transform: uppercase;
    }

    .composer-row {
      display: flex;
      gap: 10px;
    }

    .note-input {
      display: block;
      width: 100%;
      min-width: 0;
      height: 54px;
      padding: 0 17px;
      border: 1px solid #dfded4;
      border-radius: 8px;
      outline: none;
      background: #fff;
      color: var(--ink);
      font: inherit;
      font-size: 15px;
      transition: border-color .18s ease, box-shadow .18s ease;
    }

    .note-input::placeholder { color: #a2a397; }
    .note-input:focus {
      border-color: #8b9a7e;
      box-shadow: 0 0 0 3px rgba(101, 116, 90, .12);
    }

    .save-button {
      display: inline-flex;
      flex: 0 0 auto;
      align-items: center;
      justify-content: center;
      gap: 9px;
      min-width: 124px;
      height: 54px;
      padding: 0 18px;
      border: 1px solid var(--accent-dark);
      border-radius: 8px;
      background: var(--accent-dark);
      color: #fffefa;
      cursor: pointer;
      font: inherit;
      font-size: 13px;
      font-weight: 650;
      transition: background .18s ease, transform .18s ease, box-shadow .18s ease;
    }

    .save-button:hover {
      transform: translateY(-1px);
      background: #3f4c37;
      box-shadow: 0 7px 18px rgba(64, 76, 55, .16);
    }

    .save-button:active { transform: translateY(0); }
    .save-button:focus-visible, .note-input:focus-visible {
      outline: 3px solid rgba(101, 116, 90, .25);
      outline-offset: 2px;
    }

    .composer-footer {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      margin: 10px 2px 0;
      color: #96968b;
      font-size: 11px;
    }

    .notes-section { padding-top: 54px; }

    .section-heading {
      display: flex;
      align-items: end;
      justify-content: space-between;
      gap: 20px;
      margin-bottom: 17px;
    }

    .section-kicker {
      margin: 0 0 6px;
      color: var(--muted);
      font-size: 10px;
      font-weight: 750;
      letter-spacing: .16em;
      text-transform: uppercase;
    }

    h2 {
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 29px;
      font-weight: 400;
      letter-spacing: -.04em;
    }

    .note-count {
      padding: 7px 11px;
      border: 1px solid #dfdfd4;
      border-radius: 99px;
      color: #697061;
      background: rgba(255, 254, 250, .6);
      font-size: 11px;
      white-space: nowrap;
    }

    .notes-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }

    .note-card {
      position: relative;
      display: flex;
      min-height: 104px;
      flex-direction: column;
      justify-content: space-between;
      gap: 17px;
      padding: 19px 20px 16px;
      overflow-wrap: anywhere;
      border: 1px solid var(--line);
      border-radius: 10px;
      background: var(--card);
      box-shadow: 0 5px 17px rgba(45, 43, 34, .025);
      transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
    }

    .note-card:hover {
      transform: translateY(-2px);
      border-color: #d4d7c9;
      box-shadow: 0 12px 27px rgba(45, 43, 34, .065);
    }

    .note-text {
      margin: 0;
      color: #343a32;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 17px;
      line-height: 1.45;
      white-space: pre-wrap;
      overflow-wrap: anywhere;
    }

    .note-card-footer {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .note-meta {
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
      color: #959589;
      font-size: 10px;
      letter-spacing: .045em;
    }

    .delete-form { margin: 0; flex: 0 0 auto; }

    .delete-button {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 9px;
      border: 1px solid transparent;
      border-radius: 6px;
      background: transparent;
      color: #9a6258;
      cursor: pointer;
      font: inherit;
      font-size: 11px;
      font-weight: 650;
      transition: background .18s ease, border-color .18s ease, color .18s ease;
    }

    .delete-button:hover {
      border-color: #ead7d2;
      background: #fbf1ee;
      color: #87463d;
    }

    .delete-button:focus-visible {
      outline: 3px solid rgba(154, 98, 88, .2);
      outline-offset: 2px;
    }

    .note-dot {
      width: 5px;
      height: 5px;
      border-radius: 50%;
      background: #9ba58f;
    }

    .empty-state {
      padding: 48px 20px;
      border: 1px dashed #d6d3c7;
      border-radius: 10px;
      color: var(--muted);
      background: rgba(255, 254, 250, .4);
      text-align: center;
    }

    .empty-mark {
      margin-bottom: 10px;
      color: #87927d;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 30px;
    }

    .empty-state p {
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 16px;
    }

    footer {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      margin-top: 65px;
      padding-top: 18px;
      border-top: 1px solid rgba(103, 105, 91, .16);
      color: #96968b;
      font-size: 10px;
      letter-spacing: .08em;
    }

    @media (max-width: 640px) {
      .page-shell { width: min(100% - 30px, 520px); padding-top: 22px; }
      .topbar { padding-bottom: 20px; }
      .top-note { font-size: 9px; letter-spacing: .1em; }
      .intro { padding: 51px 0 27px; }
      .intro-copy { font-size: 16px; }
      .composer { padding: 15px; }
      .composer-row { flex-direction: column; }
      .save-button { width: 100%; }
      .notes-section { padding-top: 42px; }
      .notes-grid { grid-template-columns: 1fr; }
      .note-card { min-height: 91px; }
      footer { margin-top: 48px; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { scroll-behavior: auto !important; transition: none !important; }
    }
  </style>
</head>
<body>
  <main class="page-shell">
    <header class="topbar">
      <a class="brand" href="/" aria-label="Your Notes home">
        <span class="brand-mark">n.</span>
        <span class="brand-name">your notes</span>
      </a>
      <span class="top-note">A little space of your own</span>
    </header>

    <section class="intro" aria-labelledby="page-title">
      <p class="eyebrow">The personal notebook</p>
      <h1 id="page-title">Keep the little<br><em>things close.</em></h1>
      <p class="intro-copy">A thought, a reminder, a passing idea.<br>Give it a place to stay.</p>
    </section>

    <section class="composer" aria-label="Write a note">
      <form method="post" action="/add" id="note-form">
        <label class="composer-label" for="note-text">A note to remember</label>
        <div class="composer-row">
          <input
            class="note-input"
            id="note-text"
            name="text"
            type="text"
            maxlength="255"
            placeholder="Write something worth keeping…"
            autocomplete="off"
            required
          >
          <button class="save-button" type="submit">
            <span>Save note</span>
            <span aria-hidden="true">↗</span>
          </button>
        </div>
        <div class="composer-footer">
          <span>Short notes. Clear mind.</span>
          <span id="character-count" aria-live="polite">0 / 255</span>
        </div>
      </form>
    </section>

    <section class="notes-section" aria-labelledby="notes-heading">
      <div class="section-heading">
        <div>
          <p class="section-kicker">Collected thoughts</p>
          <h2 id="notes-heading">Your notes</h2>
        </div>
        <span class="note-count">{{ note_count }} {{ 'note' if note_count == 1 else 'notes' }}</span>
      </div>

      {% if notes %}
        <div class="notes-grid">
          {% for n in notes %}
            <article class="note-card">
              <p class="note-text">{{ n.text }}</p>
              <div class="note-card-footer">
                <div class="note-meta">
                  <span class="note-dot" aria-hidden="true"></span>
                  <time>{{ n.created_at.strftime('%b %d, %Y · %H:%M') if n.created_at else '' }}</time>
                </div>
                <form
                  class="delete-form"
                  method="post"
                  action="{{ url_for('delete_note', note_id=n.id) }}"
                  onsubmit="return confirm('Delete this note? This cannot be undone.');"
                >
                  <button class="delete-button" type="submit" aria-label="Delete note: {{ n.text }}">
                    <span aria-hidden="true">×</span>
                    <span>Delete</span>
                  </button>
                </form>
              </div>
            </article>
          {% endfor %}
        </div>
      {% else %}
        <div class="empty-state">
          <div class="empty-mark" aria-hidden="true">✳</div>
          <p>Your page is still blank.<br>Start with a small thought.</p>
        </div>
      {% endif %}
    </section>

    <footer>
      <span>Keep it simple.</span>
    </footer>
  </main>

  <script>
    const noteInput = document.getElementById('note-text');
    const characterCount = document.getElementById('character-count');

    function updateCharacterCount() {
      characterCount.textContent = `${noteInput.value.length} / 255`;
    }

    noteInput.addEventListener('input', updateCharacterCount);
    updateCharacterCount();
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, text, created_at FROM notes ORDER BY id DESC LIMIT 50"
            )
            notes = cur.fetchall()
    finally:
        conn.close()

    return render_template_string(PAGE, notes=notes, note_count=len(notes))


@app.route("/add", methods=["POST"])
def add():
    text = request.form.get("text", "").strip()
    if text:
        text = text[:255]
        conn = get_conn()
        try:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO notes (text) VALUES (%s)", (text,))
            conn.commit()
        finally:
            conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:note_id>", methods=["POST"])
def delete_note(note_id):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    conn = None
    try:
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute("SELECT 1")

        return "ok", 200

    except Exception:
        app.logger.exception("Health check failed")
        return "database unavailable", 503

    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

