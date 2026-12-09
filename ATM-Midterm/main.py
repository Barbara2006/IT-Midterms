# The console menu of the ATM: it asks questions, calls the bank and prints the answers.

import os

from bank import Bank
from models import ATMError
from storage import Storage

DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
MAX_PIN_ATTEMPTS = 3


# Asks for a whole number greater than 0 and keeps asking until the answer is valid.
def ask_number(prompt, example):
    while True:
        text = input(prompt).strip()
        if text.isascii() and text.isdigit() and int(text) > 0:
            return int(text)
        print(f"Please enter a whole number greater than 0, for example {example}.")


# Asks for an amount of GEL.
def ask_amount(prompt):
    return ask_number(prompt, 50)


# Asks a yes/no question and returns True for yes.
def ask_yes_no(prompt):
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer y or n.")


# Client action: shows the balance.
def check_balance(bank, client):
    print(f"Your balance: {client.balance} GEL")


# Client action: deposits money.
def deposit_money(bank, client):
    amount = ask_amount("Amount to deposit (GEL): ")
    new_balance = bank.deposit(client, amount)
    print(f"Deposited {amount} GEL. New balance: {new_balance} GEL")


# Client action: withdraws money.
def withdraw_money(bank, client):
    amount = ask_amount("Amount to withdraw (GEL, multiples of 10): ")
    new_balance = bank.withdraw(client, amount)
    print(f"Please take your cash: {amount} GEL. New balance: {new_balance} GEL")


# Client action: prints every line of the client's history file.
def show_history(bank, client):
    lines = bank.storage.read_history(client.username)
    if not lines:
        print("No transactions yet.")
    for line in lines:
        print(f"  {line}")


# Client action: sends a loan request to the admin.
def request_loan(bank, client):
    amount = ask_amount("Loan amount (GEL): ")
    loan = bank.request_loan(client, amount)
    print(f"Loan request #{loan.loan_id} for {amount} GEL was sent to the admin.")


# Client action: deletes the account; returns True so the menu logs the client out.
def delete_account(bank, client):
    if not ask_yes_no("Delete your account? This cannot be undone"):
        print("Your account stays open.")
        return False
    bank.delete_account(client)
    print("Your account and its history file were deleted.")
    return True


# Admin action: lists the loan requests that are waiting.
def show_loan_requests(bank, admin):
    loans = bank.pending_loans()
    if not loans:
        print("No loan requests are waiting.")
    for loan in loans:
        print(f"  {loan}")


# Admin action: approves one loan by its number.
def approve_loan(bank, admin):
    show_loan_requests(bank, admin)
    if bank.pending_loans():
        loan = bank.approve_loan(ask_number("Loan number to approve: ", 1))
        print(f"Loan #{loan.loan_id} approved. {loan.amount} GEL was added to {loan.username}'s balance.")


# Admin action: rejects one loan by its number.
def reject_loan(bank, admin):
    show_loan_requests(bank, admin)
    if bank.pending_loans():
        loan = bank.reject_loan(ask_number("Loan number to reject: ", 1))
        print(f"Loan #{loan.loan_id} rejected.")


ACTIONS = {
    "Check balance": check_balance,
    "Deposit": deposit_money,
    "Withdraw": withdraw_money,
    "Transaction history": show_history,
    "Request a loan": request_loan,
    "Delete account": delete_account,
    "View loan requests": show_loan_requests,
    "Approve a loan": approve_loan,
    "Reject a loan": reject_loan,
}


# The menu after logging in; each user type shows its own options (polymorphism).
def user_menu(bank, user):
    print(user.greeting())
    options = user.get_menu()
    while True:
        print(f"\n===== {user.role.upper()} MENU =====")
        for number, option in enumerate(options, start=1):
            print(f"  {number}. {option}")
        print("  0. Log out")
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("You are logged out.")
            return
        if not choice.isdigit() or not 1 <= int(choice) <= len(options):
            print("Unknown option, please choose a number from the menu.")
            continue
        option = options[int(choice) - 1]
        print(f"\n--- {option} ---")
        try:
            logged_out = ACTIONS[option](bank, user)
        except ATMError as error:
            print(f"Error: {error}")
            logged_out = False
        if logged_out:
            return


# Registration screen: username, PIN typed twice, and role.
def register_screen(bank):
    print("\n--- Register ---")
    username = input("Username: ")
    pin = input("Choose a 4-digit PIN: ").strip()
    if input("Repeat the PIN: ").strip() != pin:
        print("The PINs do not match. Please register again.")
        return
    role = "admin" if input("Role [1=client, 2=admin] (Enter = client): ").strip() == "2" else "client"
    try:
        user = bank.register(username, pin, role)
    except ATMError as error:
        print(f"Error: {error}")
        return
    print(f"Account created for {user}. You can log in now.")


# Login screen: the PIN can be tried 3 times (for ... else runs when all tries fail).
def login_screen(bank):
    print("\n--- Log in ---")
    username = input("Username: ")
    for attempt in range(1, MAX_PIN_ATTEMPTS + 1):
        user = bank.login(username, input("PIN: ").strip())
        if user is not None:
            break
        print(f"Wrong username or PIN. {MAX_PIN_ATTEMPTS - attempt} attempt(s) left.")
    else:
        print("Too many wrong attempts, back to the main menu.")
        return
    user_menu(bank, user)


# Offers two demo accounts the very first time, so the ATM can be tried right away.
def offer_demo_accounts(bank):
    if bank.users:
        return
    print("There are no accounts yet.")
    if ask_yes_no("Create two demo accounts (admin / nino)?"):
        try:
            bank.register("admin", "1357", "admin")
            nino = bank.register("nino", "2468", "client")
            bank.deposit(nino, 500)
        except ATMError as error:
            print(f"Error: {error}")
            return
        print("  admin  PIN 1357")
        print("  nino   PIN 2468  (balance 500 GEL)")


# Starts the ATM and shows the main menu until the user chooses Exit.
def main():
    try:
        bank = Bank(Storage(DATA_FOLDER))
    except ATMError as error:
        print(f"The ATM cannot start: {error}")
        return
    print("===== ATM =====")
    offer_demo_accounts(bank)
    while True:
        print("\n===== MAIN MENU =====")
        print("  1. Register")
        print("  2. Log in")
        print("  0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            register_screen(bank)
        elif choice == "2":
            login_screen(bank)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Unknown option, please choose a number from the menu.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
