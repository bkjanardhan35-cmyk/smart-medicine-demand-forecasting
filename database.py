
import sqlite3

# Connect to database
connection = sqlite3.connect("medicine.db")

# Create cursor
cursor = connection.cursor()

# Create medicine table
cursor.execute("""
CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    quantity INTEGER,
    price REAL,
    expiry TEXT
)
""")

# Save database
connection.commit()

# Close connection
connection.close()

print("Database created successfully!")
