from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import date, timedelta, datetime

app = Flask(__name__)
app.secret_key = "student-library-project-key"
DB_NAME = "library.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT,
            quantity INTEGER NOT NULL DEFAULT 1
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            return_date TEXT,
            fine REAL DEFAULT 0,
            FOREIGN KEY(book_id) REFERENCES books(id)
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def dashboard():
    conn = get_db()
    total_titles = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    total_copies = conn.execute("SELECT COALESCE(SUM(quantity), 0) FROM books").fetchone()[0]
    issued = conn.execute("SELECT COUNT(*) FROM issues WHERE return_date IS NULL").fetchone()[0]
    available = total_copies - issued
    recent = conn.execute("""
        SELECT issues.*, books.title FROM issues
        JOIN books ON books.id = issues.book_id
        ORDER BY issues.id DESC LIMIT 5
    """).fetchall()
    conn.close()
    return render_template("index.html", total_titles=total_titles,
                           total_copies=total_copies, issued=issued,
                           available=available, recent=recent)

@app.route("/books", methods=["GET", "POST"])
def books():
    conn = get_db()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        quantity = request.form.get("quantity", "1")
        if not title or not author:
            flash("Book title and author are required.", "error")
        else:
            try:
                quantity = max(1, int(quantity))
                conn.execute("INSERT INTO books (title, author, category, quantity) VALUES (?, ?, ?, ?)",
                             (title, author, category, quantity))
                conn.commit()
                flash("Book added successfully.", "success")
            except ValueError:
                flash("Quantity must be a number.", "error")
        conn.close()
        return redirect(url_for("books"))

    search = request.args.get("search", "").strip()
    rows = conn.execute("""
        SELECT b.*,
        b.quantity - (SELECT COUNT(*) FROM issues i WHERE i.book_id=b.id AND i.return_date IS NULL) AS available
        FROM books b
        WHERE b.title LIKE ? OR b.author LIKE ? OR b.category LIKE ?
        ORDER BY b.title
    """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
    conn.close()
    return render_template("books.html", books=rows, search=search)

@app.route("/issue", methods=["GET", "POST"])
def issue_book():
    conn = get_db()
    if request.method == "POST":
        book_id = request.form.get("book_id")
        student = request.form.get("student_name", "").strip()
        book = conn.execute("""
            SELECT b.*, b.quantity - (SELECT COUNT(*) FROM issues i
            WHERE i.book_id=b.id AND i.return_date IS NULL) AS available
            FROM books b WHERE b.id=?
        """, (book_id,)).fetchone()
        if not student:
            flash("Please enter the student's name.", "error")
        elif not book or book["available"] < 1:
            flash("This book is not currently available.", "error")
        else:
            today = date.today()
            due = today + timedelta(days=14)
            conn.execute("""INSERT INTO issues
                (book_id, student_name, issue_date, due_date) VALUES (?, ?, ?, ?)""",
                (book_id, student, today.isoformat(), due.isoformat()))
            conn.commit()
            flash(f"Book issued. Return it by {due.isoformat()}.", "success")
        conn.close()
        return redirect(url_for("issue_book"))

    available_books = conn.execute("""
        SELECT b.id, b.title, b.author,
        b.quantity - (SELECT COUNT(*) FROM issues i WHERE i.book_id=b.id AND i.return_date IS NULL) AS available
        FROM books b ORDER BY b.title
    """).fetchall()
    active = conn.execute("""
        SELECT issues.*, books.title FROM issues JOIN books ON books.id=issues.book_id
        WHERE issues.return_date IS NULL ORDER BY issues.due_date
    """).fetchall()
    conn.close()
    return render_template("issue.html", books=available_books, active=active)

@app.route("/return/<int:issue_id>", methods=["POST"])
def return_book(issue_id):
    conn = get_db()
    record = conn.execute("SELECT * FROM issues WHERE id=? AND return_date IS NULL", (issue_id,)).fetchone()
    if record:
        today = date.today()
        due = date.fromisoformat(record["due_date"])
        late_days = max(0, (today - due).days)
        fine = late_days * 5
        conn.execute("UPDATE issues SET return_date=?, fine=? WHERE id=?",
                     (today.isoformat(), fine, issue_id))
        conn.commit()
        flash(f"Book returned. Fine: ₹{fine:.2f}", "success")
    else:
        flash("This issue record was not found.", "error")
    conn.close()
    return redirect(url_for("issue_book"))

@app.route("/history")
def history():
    conn = get_db()
    rows = conn.execute("""
        SELECT issues.*, books.title FROM issues
        JOIN books ON books.id=issues.book_id
        ORDER BY issues.id DESC
    """).fetchall()
    conn.close()
    return render_template("history.html", records=rows)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
