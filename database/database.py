
import sqlite3
from pathlib import Path

# Create the database inside the database folder
db_path = Path(__file__).parent / "smart_gram_tax.db"

# Connect to the database
connection = sqlite3.connect(db_path)

# Create properties table
connection.execute("""
CREATE TABLE IF NOT EXISTS properties (
    property_id TEXT PRIMARY KEY,
    owner_name TEXT,
    village TEXT,
    annual_tax REAL,
    amount_paid REAL,
    due_date TEXT,
    payment_status TEXT
)
""")

# Create payment history table
connection.execute("""
CREATE TABLE IF NOT EXISTS payment_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    property_id TEXT,
    amount REAL,
    payment_date TEXT,
    payment_mode TEXT,
    FOREIGN KEY (property_id) REFERENCES properties(property_id)
)
""")

# Sample property records
properties = [
    ('SGT101', 'Ramesh', 'Sample Village', 1200, 600, '2027-03-31', 'Pending'),
    ('SGT102', 'Suresh', 'Green Village', 2000, 1000, '2027-03-31', 'Pending'),
    ('SGT103', 'Lakshmi', 'Green Village', 1500, 1500, '2027-03-31', 'Paid'),
    ('SGT104', 'Manjunath', 'Sample Village', 1800, 900, '2027-03-31', 'Pending'),
    ('SGT105', 'Anitha', 'Lakshmi Nagar', 1000, 500, '2027-03-31', 'Pending'),
    ('SGT106', 'Ravi', 'Lakshmi Nagar', 2500, 2500, '2027-03-31', 'Paid'),
    ('SGT107', 'Geetha', 'Green Village', 1600, 800, '2027-03-31', 'Pending'),
    ('SGT108', 'Kumar', 'Sample Village', 2200, 1200, '2027-03-31', 'Pending'),
    ('SGT109', 'Shobha', 'Lakshmi Nagar', 1400, 0, '2027-03-31', 'Pending')
]

connection.executemany("""
INSERT OR IGNORE INTO properties
VALUES (?, ?, ?, ?, ?, ?, ?)
""", properties)

# Sample payment history
payment_history = [
    ('SGT101', 600, '2026-10-15', 'Cash'),
    ('SGT102', 1000, '2026-11-20', 'Online'),
    ('SGT103', 1500, '2026-10-10', 'Cash'),
    ('SGT104', 900, '2026-11-05', 'Online'),
    ('SGT105', 500, '2026-09-18', 'Cash'),
    ('SGT106', 2500, '2026-10-25', 'Online'),
    ('SGT107', 800, '2026-11-12', 'Cash'),
    ('SGT108', 1200, '2026-10-30', 'Online')
]

for record in payment_history:
    connection.execute("""
    INSERT INTO payment_history
    (property_id, amount, payment_date, payment_mode)
    SELECT ?, ?, ?, ?
    WHERE NOT EXISTS (
        SELECT 1 FROM payment_history WHERE property_id = ?
    )
    """, (*record, record[0]))

connection.commit()
connection.close()

print("Smart Gram Tax database updated successfully!")
print("Total sample property records: 9")
