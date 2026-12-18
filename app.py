import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
from datetime import datetime

DB_NAME = "medicines.db"


def create_connection():
    conn = sqlite3.connect(DB_NAME)
    return conn


def create_tables():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            batch_no TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            expiry_date TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_id INTEGER NOT NULL,
            month_number INTEGER NOT NULL,
            quantity_sold INTEGER NOT NULL,
            FOREIGN KEY (medicine_id) REFERENCES medicines(id)
        )
        """
    )
    conn.commit()
    conn.close()


def add_medicine(name, batch_no, price, quantity, expiry_date):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO medicines (name, batch_no, price, quantity, expiry_date) VALUES (?, ?, ?, ?, ?)",
        (name, batch_no, price, quantity, expiry_date)
    )
    conn.commit()
    conn.close()
    print(f"Added medicine: {name}")


def get_expiry_status(expiry_date_str):
    try:
        expiry = datetime.strptime(expiry_date_str, "%Y-%m-%d")
    except ValueError:
        return "Unknown", None

    today = datetime.now()
    days_left = (expiry - today).days

    if days_left < 0:
        return "EXPIRED", days_left
    elif days_left <= 30:
        return "Expiring Soon", days_left
    else:
        return "OK", days_left


def view_medicines():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medicines")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No medicines found.")
        return

    print(f"{'ID':<4}{'Name':<15}{'Batch No':<12}{'Price':<8}{'Qty':<6}{'Expiry':<12}{'Status':<16}{'Days Left':<10}")
    print("-" * 85)
    for row in rows:
        medicine_id, name, batch_no, price, quantity, expiry_date = row
        status, days_left = get_expiry_status(expiry_date)

        if status == "EXPIRED":
            tag = "EXPIRED"
            days_display = f"{days_left} (past)"
        elif status == "Expiring Soon":
            tag = "Expiring Soon"
            days_display = str(days_left)
        else:
            tag = "OK"
            days_display = str(days_left)

        print(f"{medicine_id:<4}{name:<15}{batch_no:<12}{price:<8}{quantity:<6}{expiry_date:<12}{tag:<16}{days_display:<10}")


def view_expiry_alerts():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medicines")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No medicines found.")
        return

    expired = []
    expiring_soon = []

    for row in rows:
        medicine_id, name, batch_no, price, quantity, expiry_date = row
        status, days_left = get_expiry_status(expiry_date)
        if status == "EXPIRED":
            expired.append((medicine_id, name, batch_no, expiry_date, days_left))
        elif status == "Expiring Soon":
            expiring_soon.append((medicine_id, name, batch_no, expiry_date, days_left))

    print("\n--- Expiry Alerts ---")

    if expired:
        print("\nALREADY EXPIRED:")
        for item in expired:
            print(f"  ID {item[0]} - {item[1]} (Batch {item[2]}) - Expired on {item[3]} ({abs(item[4])} days ago)")
    else:
        print("\nNo expired medicines.")

    if expiring_soon:
        print("\nEXPIRING SOON (within 30 days):")
        for item in expiring_soon:
            print(f"  ID {item[0]} - {item[1]} (Batch {item[2]}) - Expires on {item[3]} ({item[4]} days left)")
    else:
        print("\nNo medicines expiring soon.")


def delete_medicine(medicine_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM medicines WHERE id = ?", (medicine_id,))
    conn.commit()
    conn.close()
    print(f"Deleted medicine with ID: {medicine_id}")


def add_sales_record(medicine_id, month_number, quantity_sold):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sales (medicine_id, month_number, quantity_sold) VALUES (?, ?, ?)",
        (medicine_id, month_number, quantity_sold)
    )
    conn.commit()
    conn.close()
    print("Sales record added.")


def forecast_demand(medicine_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT month_number, quantity_sold FROM sales WHERE medicine_id = ? ORDER BY month_number",
        (medicine_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    if len(rows) < 2:
        print("Not enough sales data to forecast. Add at least 2 months of sales data.")
        return

    df = pd.DataFrame(rows, columns=["month_number", "quantity_sold"])

    X = df[["month_number"]].values
    y = df["quantity_sold"].values

    model = LinearRegression()
    model.fit(X, y)

    next_month = np.array([[df["month_number"].max() + 1]])
    predicted = model.predict(next_month)[0]
    predicted = max(0, round(predicted))

    print(f"\nPast sales data:")
    print(df.to_string(index=False))
    print(f"\nPredicted demand for month {next_month[0][0]}: {predicted} units")


def main():
    create_tables()

    while True:
        print("\n--- Smart Medicine Demand Forecasting & Expiry Prediction ---")
        print("1. Add Medicine")
        print("2. View Medicines")
        print("3. Delete Medicine")
        print("4. Add Sales Record")
        print("5. Forecast Demand")
        print("6. View Expiry Alerts")
        print("7. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Medicine name: ")
            batch_no = input("Batch number: ")
            price = float(input("Price: "))
            quantity = int(input("Quantity: "))
            expiry_date = input("Expiry date (YYYY-MM-DD): ")
            add_medicine(name, batch_no, price, quantity, expiry_date)

        elif choice == "2":
            view_medicines()

        elif choice == "3":
            medicine_id = int(input("Enter ID to delete: "))
            delete_medicine(medicine_id)

        elif choice == "4":
            view_medicines()
            medicine_id = int(input("Enter Medicine ID to add sales for: "))
            month_number = int(input("Month number (e.g. 1, 2, 3...): "))
            quantity_sold = int(input("Quantity sold that month: "))
            add_sales_record(medicine_id, month_number, quantity_sold)

        elif choice == "5":
            view_medicines()
            medicine_id = int(input("Enter Medicine ID to forecast: "))
            forecast_demand(medicine_id)

        elif choice == "6":
            view_expiry_alerts()

        elif choice == "7":
            print("Exiting...")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
    