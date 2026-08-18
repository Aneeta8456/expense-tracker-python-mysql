import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Aneeta@8456",
    database="expense_tracker"
)

cursor = conn.cursor()


# Add a new expense
def add_expense():
    print("\n--- Add Expense ---")

    amount = float(input("Enter amount: "))
    expense_date = input("Enter date (YYYY-MM-DD): ")

    # Show categories
    cursor.execute("SELECT id, name FROM categories")
    categories = cursor.fetchall()

    print("\nCategories:")
    for category in categories:
        print(f"{category[0]}. {category[1]}")

    category_id = int(input("Enter category ID: "))
    payment_method = input("Enter payment method: ")

    sql = """
        INSERT INTO expenses
        (amount, expense_date, category_id, payment_method)
        VALUES (%s, %s, %s, %s)
    """

    values = (amount, expense_date, category_id, payment_method)

    cursor.execute(sql, values)
    conn.commit()

    print("Expense added successfully!")


# Add a new category
def add_category():
    print("\n--- Add Category ---")

    name = input("Enter category name: ")

    try:
        sql = "INSERT INTO categories (name) VALUES (%s)"
        cursor.execute(sql, (name,))
        conn.commit()

        print("Category added successfully!")

    except mysql.connector.IntegrityError:
        print("Category already exists.")


# View all expenses
def view_expenses():
    print("\n--- All Expenses ---")

    sql = """
        SELECT e.id, e.amount, e.expense_date,
               c.name, e.payment_method
        FROM expenses e
        JOIN categories c
        ON e.category_id = c.id
        ORDER BY e.expense_date DESC
    """

    cursor.execute(sql)
    expenses = cursor.fetchall()

    if not expenses:
        print("No expenses found.")
        return

    for expense in expenses:
        print(
            f"ID: {expense[0]} | "
            f"Amount: ₹{expense[1]} | "
            f"Date: {expense[2]} | "
            f"Category: {expense[3]} | "
            f"Payment: {expense[4]}"
        )


# View total spending for a month
def monthly_total():
    print("\n--- Monthly Spending ---")

    month = input("Enter month (YYYY-MM): ")

    sql = """
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE DATE_FORMAT(expense_date, '%Y-%m') = %s
    """

    cursor.execute(sql, (month,))
    total = cursor.fetchone()[0]

    print(f"Total spending for {month}: ₹{total}")


# View spending by category
def spending_by_category():
    print("\n--- Spending by Category ---")

    month = input("Enter month (YYYY-MM): ")
    category = input("Enter category name: ")

    sql = """
        SELECT COALESCE(SUM(e.amount), 0)
        FROM expenses e
        JOIN categories c
        ON e.category_id = c.id
        WHERE DATE_FORMAT(e.expense_date, '%Y-%m') = %s
        AND c.name = %s
    """

    cursor.execute(sql, (month, category))
    total = cursor.fetchone()[0]

    print(
        f"Spending on {category} in {month}: ₹{total}"
    )


# Main menu
def main():
    while True:
        print("\n==============================")
        print("       EXPENSE TRACKER")
        print("==============================")
        print("1. Add Expense")
        print("2. Add Category")
        print("3. View All Expenses")
        print("4. View Total Spending for a Month")
        print("5. View Spending by Category")
        print("6. Exit")
        print("==============================")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_expense()

        elif choice == "2":
            add_category()

        elif choice == "3":
            view_expenses()

        elif choice == "4":
            monthly_total()

        elif choice == "5":
            spending_by_category()

        elif choice == "6":
            print("Thank you for using Expense Tracker!")
            break

        else:
            print("Invalid choice. Please try again.")


# Start program
main()

# Close database connection
cursor.close()
conn.close()