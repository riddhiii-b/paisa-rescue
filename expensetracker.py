import csv
from datetime import date

EXPENSE_FILE = "expenses.csv"
ACCOUNT_FILE = "account.csv"
CATEGORIES = ["Food", "Clothing", "Transport", "Personal"]


def this_month():
    return date.today().strftime("%Y-%m")


def load_expenses():
    try:
        with open(EXPENSE_FILE, "r", newline="") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError:
        with open(EXPENSE_FILE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "category", "description", "amount"])
        return []


def load_account():
    try:
        with open(ACCOUNT_FILE, "r", newline="") as file:
            account = next(csv.DictReader(file))
    except (FileNotFoundError, StopIteration):
        account = {
            "monthly_budget": "0",
            "savings": "0",
            "saved_this_month": "0",
            "month": this_month(),
        }

    
    if "monthly_budget" not in account:
        account["monthly_budget"] = "0"
    if "savings" not in account:
        account["savings"] = "0"
    if "saved_this_month" not in account:
        account["saved_this_month"] = "0"
    if "month" not in account:
        account["month"] = this_month()

    # Reset only this month's savings when a new month starts.
    if account.get("month") != this_month():
        account["month"] = this_month()
        account["saved_this_month"] = "0"

    save_account(account)
    return account


def save_account(account):
    with open(ACCOUNT_FILE, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["monthly_budget", "savings", "saved_this_month", "month"],
        )
        writer.writeheader()
        writer.writerow(account)


def total_for_month(expenses, month):
    total = 0
    for expense in expenses:
        if expense["date"].startswith(month):
            total = total + float(expense["amount"])
    return total


def set_budget(account):
    try:
        budget = float(input("Enter monthly budget: Rs "))
        if budget <= 0:
            print("Budget must be more than zero.")
            return
        account["monthly_budget"] = str(budget)
        save_account(account)
        print("Budget saved.")
    except ValueError:
        print("Please enter a number.")


def add_expense(expenses, account):
    budget = float(account["monthly_budget"])
    if budget == 0:
        print("Set your budget first.")
        return

    print("Categories:", ", ".join(CATEGORIES))
    category = input("Enter category: ").title().strip()
    if category not in CATEGORIES:
        print("That category is not on the list.")
        return

    description = input("What did you buy/pay for? ")
    try:
        amount = float(input("Enter amount: Rs "))
        if amount <= 0:
            print("Amount must be more than zero.")
            return
    except ValueError:
        print("Please enter a number for the amount.")
        return

    month = this_month()
    old_total = total_for_month(expenses, month)
    new_total = old_total + amount

    new_expense = {
        "date": date.today().isoformat(),
        "category": category,
        "description": description,
        "amount": str(amount),
    }

    with open(EXPENSE_FILE, "a", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=["date", "category", "description", "amount"]
        )
        writer.writerow(new_expense)

    expenses.append(new_expense)
    print("Expense saved. Total spent this month: Rs", new_total)

    if old_total < budget * 0.80 and new_total >= budget * 0.80:
        print("ALERT: You have spent 80% of your budget.")
    if old_total < budget and new_total >= budget:
        print("WARNING: You have reached or passed your budget.")


def add_savings(expenses, account):
    budget = float(account["monthly_budget"])
    spent = total_for_month(expenses, this_month())
    available = budget - spent - float(account["saved_this_month"])

    try:
        amount = float(input("How much do you want to save? Rs "))
        if amount <= 0:
            print("Amount must be more than zero.")
        elif amount > available:
            print("You do not have enough available money.")
        else:
            account["savings"] = str(float(account["savings"]) + amount)
            account["saved_this_month"] = str(
                float(account["saved_this_month"]) + amount
            )
            save_account(account)
            print("Money added to the savings jar.")
    except ValueError:
        print("Please enter a number.")


def show_balance(expenses, account):
    budget = float(account["monthly_budget"])
    spent = total_for_month(expenses, this_month())
    saved = float(account["saved_this_month"])
    available = budget - spent - saved

    print("Monthly budget: Rs", budget)
    print("Spent this month: Rs", spent)
    print("Saved this month: Rs", saved)
    print("Available this month: Rs", available)
    print("Total in savings jar: Rs", float(account["savings"]))


def show_comparison(expenses):
    months = []
    for expense in expenses:
        month = expense["date"][:7]
        if month not in months:
            months.append(month)

    months.sort()
    if len(months) == 0:
        print("There are no expenses to compare yet.")
        return

    print("Monthly spending:")
    old_months_total = 0
    old_months_count = 0

    for month in months:
        total = total_for_month(expenses, month)
        print(month, ": Rs", total)
        if month < this_month():
            old_months_total = old_months_total + total
            old_months_count = old_months_count + 1

    if old_months_count > 0:
        average = old_months_total / old_months_count
        current_total = total_for_month(expenses, this_month())
        print("Average spending in earlier months: Rs", round(average, 2))
        print("Spending this month: Rs", round(current_total, 2))


def main():
    expenses = load_expenses()
    account = load_account()

    while True:
        print("\nPAISA RESCUE")
        print("budget — Set monthly budget")
        print("expense — Add expense")
        print("savings — Add money to savings jar")
        print("balance — View budget and balance")
        print("compare — Compare monthly spending")
        print("exit — Exit")

        choice = input("Choose an option: ").strip().lower()

        if choice == "budget":
            set_budget(account)
        elif choice == "expense":
            add_expense(expenses, account)
        elif choice == "savings":
            add_savings(expenses, account)
        elif choice == "balance":
            show_balance(expenses, account)
        elif choice == "compare":
            show_comparison(expenses)
        elif choice == "exit":
            print("Goodbye!")
            break
        else:
            print("Choose budget, expense, savings, balance, compare, or exit.")


main()
