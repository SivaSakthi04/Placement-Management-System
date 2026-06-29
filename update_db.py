import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Resume Column
try:
    cursor.execute("""
    ALTER TABLE students
    ADD COLUMN resume TEXT
    """)
    print("Resume column added")
except:
    print("Resume column already exists")

# Status Column
try:
    cursor.execute("""
    ALTER TABLE students
    ADD COLUMN status TEXT DEFAULT 'Not Placed'
    """)
    print("Status column added")
except:
    print("Status column already exists")

# Company Name Column
try:
    cursor.execute("""
    ALTER TABLE students
    ADD COLUMN company_name TEXT
    """)
    print("Company Name column added")
except:
    print("Company Name column already exists")

conn.commit()
conn.close()

print("Database Updated Successfully")