from flask import Flask, render_template, request
import sqlite3
import qrcode

app = Flask(__name__)

# CREATE DATABASE
def init_db():

    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT,
            admission_no TEXT,
            course TEXT
        )
    ''')

    conn.commit()
    conn.close()


# INITIALIZE DATABASE
init_db()


# HOME PAGE
@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':

        full_name = request.form['full_name']
        admission_no = request.form['admission_no']
        course = request.form['course']

        conn = sqlite3.connect('students.db')
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO students (full_name, admission_no, course)
            VALUES (?, ?, ?)
        ''', (full_name, admission_no, course))

        conn.commit()

        # GET STUDENT ID
        student_id = cursor.lastrowid

        # GENERATE QR CODE DATA
        qr_data = f"http://127.0.0.1:5000/student/{student_id}"

        # CREATE QR CODE
        qr = qrcode.QRCode(
            version=1,
            box_size=10,
            border=5
        )

        qr.add_data(qr_data)
        qr.make(fit=True)

        # CREATE QR IMAGE
        img = qr.make_image(fill_color="black", back_color="white")

        # SAVE QR IMAGE
        img.save(f"static/qr_codes/student_{student_id}.png")

        conn.close()

    return render_template('index.html')


# VIEW ALL STUDENTS
@app.route('/students')
def students():

    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")

    all_students = cursor.fetchall()

    conn.close()

    return render_template('students.html', students=all_students)


# STUDENT PROFILE
@app.route('/student/<int:id>')
def student_profile(id):

    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    )

    student = cursor.fetchone()

    conn.close()

    return render_template('student.html', student=student)


# RUN APPLICATION
if __name__ == '__main__':
    app.run(debug=True)