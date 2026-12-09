# Classes of the ATM: errors, users (Client and Admin) and loans.

import hashlib


# Base class for every error the ATM shows to the user.
class ATMError(Exception):
    pass


# Raised when typed data is in the wrong format.
class ValidationError(ATMError):
    pass


# Raised when a data file cannot be read or saved.
class StorageError(ATMError):
    pass


# Raised when a client tries to take more money than they have.
class InsufficientFundsError(ATMError):
    pass


# Turns a PIN into a hash, so the PIN itself is never saved in the file.
def hash_pin(pin):
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()


# Common parent of Client and Admin: a username and a hidden PIN.
class User:
    role = "user"

    def __init__(self, username, pin_hash):
        self.username = username
        self.__pin_hash = pin_hash

    # Returns True when the typed PIN is correct.
    def check_pin(self, pin):
        return hash_pin(pin) == self.__pin_hash

    # Gives the PIN hash only to the storage, so it can be saved.
    def get_pin_hash(self):
        return self.__pin_hash

    # Each user type builds its own menu (overridden in Client and Admin).
    def get_menu(self):
        return []

    # Each user type greets in its own way.
    def greeting(self):
        return f"Hello, {self.username}!"

    def __str__(self):
        return f"{self.username} ({self.role})"


# A bank client: has a balance and can deposit, withdraw and ask for loans.
class Client(User):
    role = "client"

    def __init__(self, username, pin_hash, balance=0):
        super().__init__(username, pin_hash)
        self.__balance = balance

    # Read-only access to the balance: it changes only through deposit and withdraw.
    @property
    def balance(self):
        return self.__balance

    # Adds money to the balance.
    def deposit(self, amount):
        if amount <= 0:
            raise ValidationError("The amount must be greater than 0.")
        self.__balance += amount
        return self.__balance

    # Takes money from the balance, in 10 GEL notes only.
    def withdraw(self, amount):
        if amount <= 0:
            raise ValidationError("The amount must be greater than 0.")
        if amount % 10 != 0:
            raise ValidationError("The ATM gives out 10 GEL notes, so enter a multiple of 10.")
        if amount > self.__balance:
            raise InsufficientFundsError(f"Not enough money. Your balance is {self.__balance} GEL.")
        self.__balance -= amount
        return self.__balance

    # Overrides the parent: the client's menu has money operations.
    def get_menu(self):
        return ["Check balance", "Deposit", "Withdraw", "Transaction history", "Request a loan", "Delete account"]

    # Overrides the parent: the client's greeting shows the balance.
    def greeting(self):
        return f"Hello, {self.username}! Your balance is {self.balance} GEL."


# A bank admin: has no balance, but decides on loan requests.
class Admin(User):
    role = "admin"

    # Overrides the parent: the admin's menu has loan decisions.
    def get_menu(self):
        return ["View loan requests", "Approve a loan", "Reject a loan"]

    # Overrides the parent: the admin's greeting says the role.
    def greeting(self):
        return f"Hello, {self.username}! You are logged in as an admin."


# A loan request made by a client, waiting for an admin's decision.
class Loan:
    def __init__(self, loan_id, username, amount, status="pending"):
        self.loan_id = loan_id
        self.username = username
        self.amount = amount
        self.status = status

    def __str__(self):
        return f"Loan #{self.loan_id}: {self.amount} GEL for {self.username} ({self.status})"
