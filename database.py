import sqlite3

conn = sqlite3.connect("database.db")

# Students Table
conn.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    department TEXT NOT NULL,
    cgpa REAL,
    status TEXT DEFAULT 'Not Placed',
    resume TEXT
)
""")

# Admin Table
conn.execute("""
CREATE TABLE IF NOT EXISTS admin(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# Default Admin
conn.execute("""
INSERT OR IGNORE INTO admin(id, username, password)
VALUES(1, 'admin', 'admin123')
""")

# Companies Table
conn.execute("""
CREATE TABLE IF NOT EXISTS companies(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    role TEXT NOT NULL,
    package TEXT NOT NULL
)
""")

# Drives Table
conn.execute("""
CREATE TABLE IF NOT EXISTS drives(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    drive_date TEXT NOT NULL,
    eligibility REAL NOT NULL
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    department TEXT NOT NULL,
    cgpa REAL,
    status TEXT DEFAULT 'Not Placed',
    resume TEXT
)
""")

conn.commit()
conn.close()

print("Database Created Successfully!")