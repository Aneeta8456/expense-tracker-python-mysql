import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


# ---------------- DATABASE CONNECTION ----------------

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Aneeta@8456",
    database="expense_tracker"
)

cursor = conn.cursor()


# ---------------- FUNCTIONS ----------------

def load_categories():
    cursor.execute("SELECT id, name FROM categories")
    categories = cursor.fetchall()

    category_box["values"] = [f"{c[0]} - {c[1]}" for c in categories]


def add_expense():
    try:
        amount = float(amount_entry.get())
        date = date_entry.get()
        category = category_box.get()
        payment = payment_entry.get()

        if not category or not payment or not date:
            messagebox.showwarning("Warning", "Please fill all fields.")
            return

        category_id = int(category.split(" - ")[0])

        sql = """
        INSERT INTO expenses
        (amount, expense_date, category_id, payment_method)
        VALUES (%s, %s, %s, %s)
        """

        values = (amount, date, category_id, payment)

        cursor.execute(sql, values)
        conn.commit()

        messagebox.showinfo(
            "Success",
            "Expense added successfully!"
        )

        amount_entry.delete(0, tk.END)
        date_entry.delete(0, tk.END)
        category_box.set("")
        payment_entry.delete(0, tk.END)

    except ValueError:
        messagebox.showerror(
            "Error",
            "Please enter a valid amount."
        )

    except mysql.connector.Error as error:
        messagebox.showerror(
            "Database Error",
            str(error)
        )


def add_category():
    category_window = tk.Toplevel(root)

    category_window.title("Add Category")
    category_window.geometry("300x150")

    tk.Label(
        category_window,
        text="Category Name:"
    ).pack(pady=10)

    category_entry = tk.Entry(category_window)
    category_entry.pack()

    def save_category():

        name = category_entry.get()

        if not name:
            messagebox.showwarning(
                "Warning",
                "Enter a category name."
            )
            return

        try:
            cursor.execute(
                "INSERT INTO categories (name) VALUES (%s)",
                (name,)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Category added successfully!"
            )

            category_window.destroy()

            load_categories()

        except mysql.connector.IntegrityError:
            messagebox.showerror(
                "Error",
                "Category already exists."
            )

    tk.Button(
        category_window,
        text="Save Category",
        command=save_category
    ).pack(pady=15)


def view_expenses():

    expense_window = tk.Toplevel(root)

    expense_window.title("All Expenses")
    expense_window.geometry("700x400")

    columns = (
        "ID",
        "Amount",
        "Date",
        "Category",
        "Payment"
    )

    table = ttk.Treeview(
        expense_window,
        columns=columns,
        show="headings"
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=120)

    table.pack(fill="both", expand=True)

    sql = """
    SELECT e.id,
           e.amount,
           e.expense_date,
           c.name,
           e.payment_method

    FROM expenses e

    JOIN categories c
    ON e.category_id = c.id

    ORDER BY e.expense_date DESC
    """

    cursor.execute(sql)

    expenses = cursor.fetchall()

    for expense in expenses:
        table.insert("", tk.END, values=expense)


def monthly_total():

    month = month_entry.get()

    if not month:
        messagebox.showwarning(
            "Warning",
            "Enter month in YYYY-MM format."
        )
        return

    sql = """
    SELECT COALESCE(SUM(amount), 0)

    FROM expenses

    WHERE DATE_FORMAT(
        expense_date,
        '%Y-%m'
    ) = %s
    """

    cursor.execute(sql, (month,))

    total = cursor.fetchone()[0]

    messagebox.showinfo(
        "Monthly Spending",
        f"Total spending for {month}: ₹{total}"
    )


def category_spending():

    month = category_month_entry.get()

    category = category_spending_box.get()

    if not month or not category:
        messagebox.showwarning(
            "Warning",
            "Enter month and category."
        )
        return

    sql = """
    SELECT COALESCE(SUM(e.amount), 0)

    FROM expenses e

    JOIN categories c
    ON e.category_id = c.id

    WHERE DATE_FORMAT(
        e.expense_date,
        '%Y-%m'
    ) = %s

    AND c.name = %s
    """

    cursor.execute(
        sql,
        (month, category)
    )

    total = cursor.fetchone()[0]

    messagebox.showinfo(
        "Category Spending",
        f"{category} spending in {month}: ₹{total}"
    )


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()

root.title("Expense Tracker")

root.geometry("600x650")

root.resizable(False, False)


title = tk.Label(
    root,
    text="EXPENSE TRACKER",
    font=("Arial", 22, "bold")
)

title.pack(pady=20)


# Amount

tk.Label(
    root,
    text="Amount"
).pack()

amount_entry = tk.Entry(
    root,
    width=40
)

amount_entry.pack(pady=5)


# Date

tk.Label(
    root,
    text="Date (YYYY-MM-DD)"
).pack()

date_entry = tk.Entry(
    root,
    width=40
)

date_entry.pack(pady=5)


# Category

tk.Label(
    root,
    text="Category"
).pack()

category_box = ttk.Combobox(
    root,
    width=37,
    state="readonly"
)

category_box.pack(pady=5)


# Payment

tk.Label(
    root,
    text="Payment Method"
).pack()

payment_entry = tk.Entry(
    root,
    width=40
)

payment_entry.pack(pady=5)


# Buttons

tk.Button(
    root,
    text="Add Expense",
    width=30,
    command=add_expense
).pack(pady=10)


tk.Button(
    root,
    text="Add Category",
    width=30,
    command=add_category
).pack(pady=5)


tk.Button(
    root,
    text="View All Expenses",
    width=30,
    command=view_expenses
).pack(pady=5)


# Monthly spending

tk.Label(
    root,
    text="Month (YYYY-MM)"
).pack(pady=(20, 5))

month_entry = tk.Entry(
    root,
    width=40
)

month_entry.pack()

tk.Button(
    root,
    text="View Monthly Total",
    width=30,
    command=monthly_total
).pack(pady=8)


# Category spending

tk.Label(
    root,
    text="Category Spending"
).pack(pady=(15, 5))

category_month_entry = tk.Entry(
    root,
    width=40
)

category_month_entry.pack(pady=3)

category_spending_box = ttk.Combobox(
    root,
    width=37,
    state="readonly"
)

category_spending_box.pack(pady=3)


tk.Button(
    root,
    text="View Category Spending",
    width=30,
    command=category_spending
).pack(pady=8)


# Load categories

load_categories()

# Also load category names for spending

cursor.execute(
    "SELECT name FROM categories"
)

category_names = [
    row[0]
    for row in cursor.fetchall()
]

category_spending_box["values"] = category_names


# Start application

root.mainloop()


# Close database connection

cursor.close()
conn.close()