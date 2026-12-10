# The bank: every ATM operation, with its rules, lives here.

import re
from datetime import datetime

from models import ATMError, Admin, Client, Loan, ValidationError, hash_pin

USERNAME_PATTERN = re.compile(r"^[a-z][a-z0-9_]{2,19}$")
PIN_PATTERN = re.compile(r"^[0-9]{4}$")


# Returns the current date and time as text, for the history file.
def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# Holds all users and loans and performs every ATM operation.
class Bank:
    # Loads users and loans from the text files when the bank starts.
    def __init__(self, storage):
        self.storage = storage
        self.users = storage.load_users()
        self.loans = storage.load_loans()

    # Saves users and loans back to the text files.
    def save(self):
        self.storage.save_users(self.users)
        self.storage.save_loans(self.loans)

    # Finds a user by username, or returns None if there is no such user.
    def find_user(self, username):
        for user in self.users:
            if user.username == username:
                return user
        return None

    # Creates a new client or admin after checking the username and PIN.
    def register(self, username, pin, role="client"):
        username = username.strip().lower()
        if not USERNAME_PATTERN.match(username):
            raise ValidationError("Username must be 3-20 characters: letters, digits or _, starting with a letter.")
        if not PIN_PATTERN.match(pin):
            raise ValidationError("PIN must be exactly 4 digits.")
        if self.find_user(username) is not None:
            raise ValidationError(f"The username {username} is already taken.")
        if role == "admin":
            user = Admin(username, hash_pin(pin))
        else:
            user = Client(username, hash_pin(pin))
        self.users.append(user)
        self.save()
        return user

    # Returns the user if the username and PIN are correct, otherwise None.
    def login(self, username, pin):
        user = self.find_user(username.strip().lower())
        if user is not None and user.check_pin(pin):
            return user
        return None

    # Puts money on a client's balance and writes it to the history file.
    def deposit(self, client, amount):
        new_balance = client.deposit(amount)
        self.save()
        self.storage.add_history(client.username, f"{now()} deposit {amount} GEL, balance {new_balance} GEL")
        return new_balance

    # Takes money from a client's balance and writes it to the history file.
    def withdraw(self, client, amount):
        new_balance = client.withdraw(amount)
        self.save()
        self.storage.add_history(client.username, f"{now()} withdrawal {amount} GEL, balance {new_balance} GEL")
        return new_balance

    # Creates a loan request; a client can have only one request waiting at a time.
    def request_loan(self, client, amount):
        if amount <= 0:
            raise ValidationError("The amount must be greater than 0.")
        for loan in self.loans:
            if loan.username == client.username and loan.status == "pending":
                raise ATMError("You already have a loan request waiting for an admin.")
        next_id = 1
        for loan in self.loans:
            if loan.loan_id >= next_id:
                next_id = loan.loan_id + 1
        loan = Loan(next_id, client.username, amount)
        self.loans.append(loan)
        self.save()
        return loan

    # Returns all loan requests that are still waiting.
    def pending_loans(self):
        waiting = []
        for loan in self.loans:
            if loan.status == "pending":
                waiting.append(loan)
        return waiting

    # Finds a waiting loan by its number.
    def find_pending_loan(self, loan_id):
        for loan in self.pending_loans():
            if loan.loan_id == loan_id:
                return loan
        raise ATMError(f"There is no waiting loan with number {loan_id}.")

    # Approves a loan: the money is added to the client's balance.
    def approve_loan(self, loan_id):
        loan = self.find_pending_loan(loan_id)
        client = self.find_user(loan.username)
        if client is None:
            raise ATMError(f"The client {loan.username} no longer exists.")
        loan.status = "approved"
        new_balance = client.deposit(loan.amount)
        self.save()
        self.storage.add_history(client.username, f"{now()} loan {loan.amount} GEL, balance {new_balance} GEL")
        return loan

    # Rejects a loan: nothing changes on the client's balance.
    def reject_loan(self, loan_id):
        loan = self.find_pending_loan(loan_id)
        loan.status = "rejected"
        self.save()
        return loan

    # Deletes a client's account and history file; the balance must be 0 first.
    def delete_account(self, client):
        if client.balance > 0:
            raise ATMError(f"Withdraw your {client.balance} GEL before deleting the account.")
        self.users.remove(client)
        kept_loans = []
        for loan in self.loans:
            if loan.username != client.username or loan.status != "pending":
                kept_loans.append(loan)
        self.loans = kept_loans
        self.save()
        self.storage.delete_history(client.username)
