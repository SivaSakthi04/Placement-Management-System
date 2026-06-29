
from flask import Flask, render_template, request, redirect, Response
import sqlite3
from datetime import datetime
import csv
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(app.root_path, "static", "resumes")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ================= HOME =================

@app.route('/')
def home():
    return render_template('index.html')


# ================= ADMIN LOGIN =================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        )

        admin = cursor.fetchone()

        conn.close()

        if admin:
            return redirect('/dashboard')
        else:
            return "Invalid Username or Password"

    return render_template('login.html')


# ================= DASHBOARD =================


from datetime import datetime

@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM companies")
    total_companies = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM drives")
    total_drives = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM students WHERE status='Placed'"
    )
    placed_students = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM students WHERE status='In Progress'"
    )
    in_progress_students = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM students WHERE status='Not Placed'"
    )
    not_placed_students = cursor.fetchone()[0]

    cursor.execute("""
    SELECT department, COUNT(*)
    FROM students
    GROUP BY department
    """)
    department_data = cursor.fetchall()

    if total_students > 0:
        placement_percentage = round(
            (placed_students / total_students) * 100,
            2
        )
    else:
        placement_percentage = 0

    current_date = datetime.now().strftime("%d-%m-%Y")

    conn.close()

    return render_template(
        "dashboard.html",
        total_students=total_students,
        total_companies=total_companies,
        total_drives=total_drives,
        placed_students=placed_students,
        in_progress_students=in_progress_students,
        not_placed_students=not_placed_students,
        placement_percentage=placement_percentage,
        current_date=current_date,
        department_data=department_data
    )




# ================= REGISTER STUDENT =================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        cgpa = request.form['cgpa']
        status = request.form['status']

        # Resume Upload
        resume_file = request.files['resume']

        resume_name = ""

        if resume_file and resume_file.filename != "":

            resume_name = secure_filename(
                resume_file.filename
            )

            resume_file.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    resume_name
                )
            )

        conn = sqlite3.connect("database.db")

        conn.execute(
            """
            INSERT INTO students
            (name,email,department,cgpa,status,resume)
            VALUES (?,?,?,?,?,?)
            """,
            (
                name,
                email,
                department,
                cgpa,
                status,
                resume_name
            )
        )

        conn.commit()
        conn.close()

        return redirect('/students')

    return render_template('register.html')
# ================= VIEW STUDENTS =================

@app.route('/students')
def students():

    search = request.args.get('search', '')

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if search:
        cursor.execute("""
            SELECT id,name,email,department,cgpa,status,resume
            FROM students
            WHERE name LIKE ? OR department LIKE ?
            ORDER BY id ASC
        """,
        (
            f"%{search}%",
            f"%{search}%"
        ))
    else:
        cursor.execute("""
            SELECT id,name,email,department,cgpa,status,resume
            FROM students
            ORDER BY id ASC
        """)

    students = cursor.fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=students,
        search=search
    )




# ================= EDIT STUDENT =================

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        cgpa = request.form['cgpa']
        status = request.form['status']

        try:

            cursor.execute(
                """
                UPDATE students
                SET name=?,
                    email=?,
                    department=?,
                    cgpa=?,
                    status=?
                WHERE id=?
                """,
                (
                    name,
                    email,
                    department,
                    cgpa,
                    status,
                    id
                )
            )

            conn.commit()

            return redirect('/students')

        except Exception as e:

            print("Error:", e)

        finally:

            conn.close()

    cursor.execute(
        """
        SELECT * FROM students
        WHERE id=?
        """,
        (id,)
    )

    student = cursor.fetchone()

    conn.close()

    return render_template(
        'edit.html',
        student=student
    )


# ================= DELETE STUDENT =================

@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id=?", (id,))

    # Create new table
    cur.execute("""
    CREATE TABLE students_new (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        department TEXT,
        cgpa REAL,
        status TEXT,
        resume TEXT
    )
    """)

    # Copy data
    cur.execute("""
    INSERT INTO students_new(name, email, department, cgpa, status, resume)
    SELECT name, email, department, cgpa, status, resume
    FROM students
    """)

    # Replace old table
    cur.execute("DROP TABLE students")
    cur.execute("ALTER TABLE students_new RENAME TO students")

    conn.commit()
    conn.close()

    return redirect("/students")


# ================= PLACE STUDENT =================

@app.route('/place_student/<int:id>')
def place_student(id):

    conn = sqlite3.connect("database.db")

    conn.execute(
        """
        UPDATE students
        SET status='Placed',
            company_name='TCS'
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/students')

@app.route('/fix_company')
def fix_company():

    conn = sqlite3.connect("database.db")

    conn.execute("""
    UPDATE students
    SET company_name='TCS'
    WHERE status='Placed'
    """)

    conn.commit()
    conn.close()

    return "Company Updated Successfully"



    conn = sqlite3.connect("database.db")

    conn.execute("""
    UPDATE students
    SET company_name='TCS'
    WHERE status='Placed'
    """)

    conn.commit()
    conn.close()

    return "Company Updated Successfully"


    # ================= DRIVES =================

@app.route('/drives', methods=['GET', 'POST'])
def drives():

    if request.method == 'POST':

        company_name = request.form['company_name']
        drive_date = request.form['drive_date']
        eligibility = request.form['eligibility']

        conn = sqlite3.connect("database.db")

        conn.execute(
            """
            INSERT INTO drives
            (company_name, drive_date, eligibility)
            VALUES (?, ?, ?)
            """,
            (company_name, drive_date, eligibility)
        )

        conn.commit()
        conn.close()

        return redirect('/view_drives')

    return render_template('drives.html')


@app.route('/view_drives')
def view_drives():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM drives")

    drives = cursor.fetchall()

    conn.close()

    return render_template(
        'view_drives.html',
        drives=drives
    )


@app.route('/delete_drive/<int:id>')
def delete_drive(id):

    conn = sqlite3.connect("database.db")

    conn.execute(
        "DELETE FROM drives WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_drives')

    # ================= EDIT DRIVE =================

@app.route('/edit_drive/<int:id>', methods=['GET', 'POST'])
def edit_drive(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == 'POST':

        company_name = request.form['company_name']
        drive_date = request.form['drive_date']
        eligibility = request.form['eligibility']

        cursor.execute("""
        UPDATE drives
        SET company_name=?,
            drive_date=?,
            eligibility=?
        WHERE id=?
        """, (company_name, drive_date, eligibility, id))

        conn.commit()
        conn.close()

        return redirect('/view_drives')

    cursor.execute(
        "SELECT * FROM drives WHERE id=?",
        (id,)
    )

    drive = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_drive.html",
        drive=drive
    )


# ================= ELIGIBLE STUDENTS =================

@app.route('/eligible_students')
def eligible_students():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM students
        WHERE cgpa >= 7.0
        """
    )

    students = cursor.fetchall()

    conn.close()

    return render_template(
        "eligible_students.html",
        students=students
    )

    # ================= PLACED STUDENTS =================

@app.route('/placed_students')
def placed_students():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM students
        WHERE status='Placed'
        """
    )

    students = cursor.fetchall()

    conn.close()

    return render_template(
        "placed_students.html",
        students=students
    )



# ================= COMPANY MANAGEMENT =================

@app.route('/companies', methods=['GET', 'POST'])
def companies():

    if request.method == 'POST':

        company_name = request.form['company_name']
        role = request.form['role']
        package = request.form['package']

        conn = sqlite3.connect("database.db")

        conn.execute(
            """
            INSERT INTO companies
            (company_name, role, package)
            VALUES (?, ?, ?)
            """,
            (company_name, role, package)
        )

        conn.commit()
        conn.close()

        return redirect('/view_companies')

    return render_template('companies.html')


# ================= VIEW COMPANIES =================

@app.route('/view_companies')
def view_companies():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM companies")

    companies = cursor.fetchall()

    conn.close()

    return render_template(
        'view_companies.html',
        companies=companies
    )

    # ================= EDIT COMPANY =================

@app.route('/edit_company/<int:id>', methods=['GET', 'POST'])
def edit_company(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == 'POST':

        company_name = request.form['company_name']
        role = request.form['role']
        package = request.form['package']

        cursor.execute(
            """
            UPDATE companies
            SET company_name=?,
                role=?,
                package=?
            WHERE id=?
            """,
            (company_name, role, package, id)
        )

        conn.commit()
        conn.close()

        return redirect('/view_companies')

    cursor.execute(
        "SELECT * FROM companies WHERE id=?",
        (id,)
    )

    company = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_company.html',
        company=company
    )

    @app.route('/logout')
    def logout():
        return redirect('/login')



# ================= DELETE COMPANY =================

@app.route('/delete_company/<int:id>')
def delete_company(id):

    conn = sqlite3.connect("database.db")

    conn.execute(
        "DELETE FROM companies WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_companies')

    # ================= LOGOUT =================

@app.route('/logout')
def logout():
    return redirect('/login')

    # ================= REPORT =================

@app.route('/report')
def report():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Companies
    cursor.execute("SELECT COUNT(*) FROM companies")
    total_companies = cursor.fetchone()[0]

    # Total Drives
    cursor.execute("SELECT COUNT(*) FROM drives")
    total_drives = cursor.fetchone()[0]

    # Placed Students
    cursor.execute(
        "SELECT COUNT(*) FROM students WHERE status='Placed'"
    )
    placed_students = cursor.fetchone()[0]

    # Not Placed
    not_placed = total_students - placed_students

    # Placement Percentage
    if total_students > 0:
        placement_percentage = round(
            (placed_students / total_students) * 100,
            2
        )
    else:
        placement_percentage = 0

    # Company Wise Placed Students
    cursor.execute("""
        SELECT company_name, COUNT(*)
        FROM students
        WHERE status='Placed'
        GROUP BY company_name
    """)
    company_report = cursor.fetchall()

    conn.close()

    return render_template(
        "report.html",
        total_students=total_students,
        total_companies=total_companies,
        total_drives=total_drives,
        placed_students=placed_students,
        not_placed=not_placed,
        placement_percentage=placement_percentage,
        company_report=company_report
    )


@app.route('/export_report')
def export_report():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id,name,email,department,cgpa,status
    FROM students
    """)

    data = cursor.fetchall()

    conn.close()

    def generate():
        yield "ID,Name,Email,Department,CGPA,Status\n"

        for row in data:
            yield f"{row[0]},{row[1]},{row[2]},{row[3]},{row[4]},{row[5]}\n"

    return Response(
        generate(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=placement_report.csv"
        }
    )

if __name__ == "__main__":
    app.run(debug=True)

 


# ================= MAIN =================

if __name__ == "__main__":
    app.run(debug=True)
