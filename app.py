from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import sqlite3
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create uploads folder if not exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 🔹 Create DB
def init_db():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        status TEXT,
        file TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


# 🔹 Home
@app.route("/")
def home():
    return render_template("index.html")


# 🔹 Add Book + Upload PDF
@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"]
    author = request.form["author"]

    file = request.files["file"]

    filename = file.filename
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    file.save(filepath)

    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO books (title, author, status, file) VALUES (?, ?, ?, ?)",
        (title, author, "Not Started", filename)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("books"))


# 🔹 Show Books
@app.route("/books")
def books():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM books")
    data = cursor.fetchall()

    conn.close()

    return render_template("books.html", books=data)


# 🔹 Delete
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM books WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("books"))


# 🔹 Edit Page
@app.route("/edit/<int:id>")
def edit(id):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM books WHERE id = ?", (id,))
    book = cursor.fetchone()

    conn.close()

    return render_template("edit.html", book=book)


# 🔹 Update
@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    title = request.form["title"]
    author = request.form["author"]
    status = request.form["status"]

    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE books 
        SET title = ?, author = ?, status = ?
        WHERE id = ?
    """, (title, author, status, id))

    conn.commit()
    conn.close()

    return redirect(url_for("books"))


# 🔹 Open PDF
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(debug=True)