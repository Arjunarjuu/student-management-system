from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def create_table():
    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT
    )
    ''')

    conn.commit()
    conn.close()

create_table()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add', methods=['POST'])
def add_student():
    name = request.form['name']
    email = request.form['email']

    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students (name, email) VALUES (?, ?)",
        (name, email)
    )

    conn.commit()
    conn.close()

    return redirect('/students')

@app.route('/students')
def students():
    search = request.args.get('search', '')

    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE name LIKE ?",
        ('%' + search + '%',)
    )

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'students.html',
        students=data
    )

# if __name__ == '__main__':
#     app.run(debug=True)

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect('/students')

@app.route('/edit/<int:id>')
def edit(id):
    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()

    conn.close()

    return render_template('edit.html', student=student)


@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    name = request.form['name']
    email = request.form['email']

    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE students SET name=?, email=? WHERE id=?",
        (name, email, id)
    )

    conn.commit()
    conn.close()

    return redirect('/students')

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT name FROM students ORDER BY id DESC LIMIT 1")
    latest = cursor.fetchone()
    latest_student = latest[0] if latest else "No Students"

    cursor.execute("SELECT COUNT(email) FROM students")
    total_emails = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total_students=total_students,
        latest_student=latest_student,
        total_emails=total_emails
    )

if __name__ == '__main__':
    app.run(debug=True)
