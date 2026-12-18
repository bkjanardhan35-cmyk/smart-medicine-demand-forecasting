import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

DB_NAME = "medicines.db"


def create_connection():
    return sqlite3.connect(DB_NAME)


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


class MedicineApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Medicine Demand Forecasting & Expiry Prediction")
        self.root.geometry("1000x650")

        title_label = tk.Label(
            root, text="Smart Medicine Demand Forecasting & Expiry Prediction",
            font=("Arial", 15, "bold")
        )
        title_label.pack(pady=8)

        # ---- Dashboard summary cards ----
        self.summary_frame = tk.Frame(root)
        self.summary_frame.pack(pady=5, fill="x", padx=10)

        self.card_total = self.make_card(self.summary_frame, "Total Medicines", "0", "#4da6ff")
        self.card_expired = self.make_card(self.summary_frame, "Expired", "0", "#ff4d4d")
        self.card_expiring = self.make_card(self.summary_frame, "Expiring Soon", "0", "#ffb84d")
        self.card_stock = self.make_card(self.summary_frame, "Total Stock Units", "0", "#90ee90")

        # Legend
        legend_frame = tk.Frame(root)
        legend_frame.pack(pady=(5, 5))
        tk.Label(legend_frame, text="  EXPIRED  ", bg="#ff4d4d", fg="white").pack(side="left", padx=5)
        tk.Label(legend_frame, text="  Expiring Soon (within 30 days)  ", bg="#ffb84d", fg="black").pack(side="left", padx=5)
        tk.Label(legend_frame, text="  OK  ", bg="#90ee90", fg="black").pack(side="left", padx=5)

        # Table frame
        table_frame = tk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("ID", "Name", "Batch No", "Price", "Qty", "Expiry", "Status", "Days Left")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill="both", expand=True)

        self.tree.tag_configure("expired", background="#ff4d4d")
        self.tree.tag_configure("expiring_soon", background="#ffb84d")
        self.tree.tag_configure("ok", background="#90ee90")

        # Buttons frame
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Add Medicine", width=15, command=self.add_medicine).grid(row=0, column=0, padx=5)
        tk.Button(button_frame, text="Delete Medicine", width=15, command=self.delete_medicine).grid(row=0, column=1, padx=5)
        tk.Button(button_frame, text="Add Sales Record", width=15, command=self.add_sales).grid(row=0, column=2, padx=5)
        tk.Button(button_frame, text="Forecast Demand", width=15, command=self.forecast_demand).grid(row=0, column=3, padx=5)
        tk.Button(button_frame, text="Expiry Alerts", width=15, command=self.show_expiry_alerts).grid(row=0, column=4, padx=5)
        tk.Button(button_frame, text="Refresh", width=15, command=self.load_medicines).grid(row=0, column=5, padx=5)

        self.load_medicines()

    def make_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg=color, bd=1, relief="solid")
        card.pack(side="left", expand=True, fill="both", padx=5, pady=5)
        value_label = tk.Label(card, text=value, font=("Arial", 18, "bold"), bg=color)
        value_label.pack(pady=(10, 0))
        title_label = tk.Label(card, text=title, font=("Arial", 10), bg=color)
        title_label.pack(pady=(0, 10))
        return value_label

    def load_medicines(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM medicines")
        rows = cursor.fetchall()
        conn.close()

        total_count = len(rows)
        expired_count = 0
        expiring_count = 0
        total_stock = 0

        for row in rows:
            medicine_id, name, batch_no, price, quantity, expiry_date = row
            status, days_left = get_expiry_status(expiry_date)
            total_stock += quantity

            if status == "EXPIRED":
                tag = "expired"
                status_display = "EXPIRED"
                days_display = f"{days_left} (past)"
                expired_count += 1
            elif status == "Expiring Soon":
                tag = "expiring_soon"
                status_display = "Expiring Soon"
                days_display = str(days_left)
                expiring_count += 1
            else:
                tag = "ok"
                status_display = "OK"
                days_display = str(days_left)

            values = (medicine_id, name, batch_no, price, quantity, expiry_date, status_display, days_display)
            self.tree.insert("", "end", values=values, tags=(tag,))

        self.card_total.config(text=str(total_count))
        self.card_expired.config(text=str(expired_count))
        self.card_expiring.config(text=str(expiring_count))
        self.card_stock.config(text=str(total_stock))

    def add_medicine(self):
        name = simpledialog.askstring("Add Medicine", "Medicine name:")
        if not name:
            return
        batch_no = simpledialog.askstring("Add Medicine", "Batch number:")
        price = simpledialog.askfloat("Add Medicine", "Price:")
        quantity = simpledialog.askinteger("Add Medicine", "Quantity:")
        expiry_date = simpledialog.askstring("Add Medicine", "Expiry date (YYYY-MM-DD):")

        if None in (batch_no, price, quantity, expiry_date):
            messagebox.showwarning("Incomplete", "All fields are required.")
            return

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO medicines (name, batch_no, price, quantity, expiry_date) VALUES (?, ?, ?, ?, ?)",
            (name, batch_no, price, quantity, expiry_date)
        )
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"Added medicine: {name}")
        self.load_medicines()

    def get_selected_id(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("No selection", "Please select a medicine from the table first.")
            return None
        values = self.tree.item(selected, "values")
        return int(values[0])

    def delete_medicine(self):
        medicine_id = self.get_selected_id()
        if medicine_id is None:
            return
        confirm = messagebox.askyesno("Confirm Delete", f"Delete medicine ID {medicine_id}?")
        if not confirm:
            return

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM medicines WHERE id = ?", (medicine_id,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Deleted", f"Deleted medicine ID {medicine_id}")
        self.load_medicines()

    def add_sales(self):
        medicine_id = self.get_selected_id()
        if medicine_id is None:
            return

        month_number = simpledialog.askinteger("Add Sales Record", "Month number (e.g. 1, 2, 3...):")
        quantity_sold = simpledialog.askinteger("Add Sales Record", "Quantity sold that month:")

        if month_number is None or quantity_sold is None:
            return

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO sales (medicine_id, month_number, quantity_sold) VALUES (?, ?, ?)",
            (medicine_id, month_number, quantity_sold)
        )

        # Automatically reduce stock
        cursor.execute("SELECT quantity FROM medicines WHERE id = ?", (medicine_id,))
        result = cursor.fetchone()
        if result:
            current_qty = result[0]
            new_qty = max(0, current_qty - quantity_sold)
            cursor.execute("UPDATE medicines SET quantity = ? WHERE id = ?", (new_qty, medicine_id))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Sales record added and stock updated.")
        self.load_medicines()

    def forecast_demand(self):
        medicine_id = self.get_selected_id()
        if medicine_id is None:
            return

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT month_number, quantity_sold FROM sales WHERE medicine_id = ? ORDER BY month_number",
            (medicine_id,)
        )
        rows = cursor.fetchall()

        cursor.execute("SELECT name, quantity, expiry_date FROM medicines WHERE id = ?", (medicine_id,))
        med_info = cursor.fetchone()
        conn.close()

        if len(rows) < 2:
            messagebox.showwarning("Not enough data", "Add at least 2 months of sales data to forecast.")
            return

        medicine_name, current_stock, expiry_date = med_info
        status, days_left = get_expiry_status(expiry_date)

        df = pd.DataFrame(rows, columns=["month_number", "quantity_sold"])
        X = df[["month_number"]].values
        y = df["quantity_sold"].values

        model = LinearRegression()
        model.fit(X, y)

        next_month = np.array([[df["month_number"].max() + 1]])
        predicted = model.predict(next_month)[0]
        predicted = max(0, round(predicted))

        accuracy = model.score(X, y) * 100

        # Open new window with dashboard-style forecast
        win = tk.Toplevel(self.root)
        win.title(f"Forecast - {medicine_name}")
        win.geometry("750x600")

        tk.Label(win, text=f"Demand Forecast - {medicine_name}", font=("Arial", 14, "bold")).pack(pady=10)

        # Cards row
        cards_frame = tk.Frame(win)
        cards_frame.pack(fill="x", padx=10, pady=5)

        def mini_card(parent, title, value, color):
            c = tk.Frame(parent, bg=color, bd=1, relief="solid")
            c.pack(side="left", expand=True, fill="both", padx=5)
            tk.Label(c, text=str(value), font=("Arial", 14, "bold"), bg=color).pack(pady=(8, 0))
            tk.Label(c, text=title, font=("Arial", 9), bg=color).pack(pady=(0, 8))

        mini_card(cards_frame, "Current Stock", current_stock, "#4da6ff")
        mini_card(cards_frame, "Days to Expiry", days_left, "#ffb84d" if status == "Expiring Soon" else "#ff4d4d" if status == "EXPIRED" else "#90ee90")
        mini_card(cards_frame, "Predicted Next Month", f"{predicted} units", "#90ee90")
        mini_card(cards_frame, "Forecast Accuracy", f"{accuracy:.0f}%", "#c299fc")

        # Matplotlib chart embedded
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.plot(df["month_number"], df["quantity_sold"], marker="o", label="Actual Sales", color="blue")
        ax.scatter(next_month[0][0], predicted, color="red", s=100, zorder=5, label="Predicted")
        trend_x = np.append(df["month_number"].values, next_month[0][0])
        trend_y = model.predict(trend_x.reshape(-1, 1))
        ax.plot(trend_x, trend_y, linestyle="--", color="gray", label="Trend Line")
        ax.set_title(f"Sales Trend - {medicine_name}")
        ax.set_xlabel("Month")
        ax.set_ylabel("Quantity Sold")
        ax.legend()
        ax.grid(True, alpha=0.3)

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def show_expiry_alerts(self):
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM medicines")
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            messagebox.showinfo("Expiry Alerts", "No medicines found.")
            return

        expired = []
        expiring_soon = []

        for row in rows:
            medicine_id, name, batch_no, price, quantity, expiry_date = row
            status, days_left = get_expiry_status(expiry_date)
            if status == "EXPIRED":
                expired.append(f"ID {medicine_id} - {name} (Batch {batch_no}) - Expired on {expiry_date} ({abs(days_left)} days ago)")
            elif status == "Expiring Soon":
                expiring_soon.append(f"ID {medicine_id} - {name} (Batch {batch_no}) - Expires on {expiry_date} ({days_left} days left)")

        message = ""
        if expired:
            message += "ALREADY EXPIRED:\n" + "\n".join(expired) + "\n\n"
        else:
            message += "No expired medicines.\n\n"

        if expiring_soon:
            message += "EXPIRING SOON (within 30 days):\n" + "\n".join(expiring_soon)
        else:
            message += "No medicines expiring soon."

        messagebox.showinfo("Expiry Alerts", message)


if __name__ == "__main__":
    create_tables()
    root = tk.Tk()
    app = MedicineApp(root)
    root.mainloop()