# Reads and writes the ATM's text files: accounts, loans and each client's history.

import os
import re

from models import Admin, Client, Loan, StorageError

NUMBER_PATTERN = re.compile(r"^[0-9]+$")
LOAN_STATUSES = ("pending", "approved", "rejected")


# True when the text is made only of the digits 0-9.
def is_number(text):
    return NUMBER_PATTERN.match(text) is not None


# Everything that touches a file goes through this class.
class Storage:
    # Remembers where the files are and creates the folders if they are missing.
    def __init__(self, folder):
        self.folder = folder
        self.accounts_file = os.path.join(folder, "accounts.txt")
        self.loans_file = os.path.join(folder, "loans.txt")
        self.history_folder = os.path.join(folder, "history")
        try:
            os.makedirs(self.history_folder, exist_ok=True)
        except OSError as error:
            raise StorageError(f"Cannot create the data folder {self.history_folder}: {error}")

    # Reads every line of a file into a list (an empty list if the file does not exist).
    def read_lines(self, path):
        if not os.path.exists(path):
            return []
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as file:
                lines = file.readlines()
        except OSError as error:
            raise StorageError(f"Cannot read {path}: {error}")
        result = []
        for line in lines:
            line = line.strip()
            if line != "":
                result.append(line)
        return result

    # Writes a list of lines to a file, replacing what was there before.
    def write_lines(self, path, lines):
        try:
            with open(path, "w", encoding="utf-8") as file:
                for line in lines:
                    file.write(line + "\n")
        except OSError as error:
            raise StorageError(f"Cannot save {path}: {error}")

    # Loads users from accounts.txt, one per line: username,role,pin_hash,balance
    def load_users(self):
        users = []
        usernames = []
        for line in self.read_lines(self.accounts_file):
            parts = line.split(",")
            if len(parts) != 4 or parts[1] not in ("client", "admin") or not is_number(parts[3]) or parts[0] in usernames:
                print(f"Skipped a damaged line in accounts.txt: {line}")
                continue
            username, role, pin_hash, balance = parts
            usernames.append(username)
            if role == "admin":
                users.append(Admin(username, pin_hash))
            else:
                users.append(Client(username, pin_hash, int(balance)))
        return users

    # Saves all users to accounts.txt (admins are saved with balance 0).
    def save_users(self, users):
        lines = []
        for user in users:
            if isinstance(user, Client):
                balance = user.balance
            else:
                balance = 0
            lines.append(f"{user.username},{user.role},{user.get_pin_hash()},{balance}")
        self.write_lines(self.accounts_file, lines)

    # Loads loans from loans.txt, one per line: id,username,amount,status
    def load_loans(self):
        loans = []
        loan_ids = []
        for line in self.read_lines(self.loans_file):
            parts = line.split(",")
            if len(parts) != 4 or not is_number(parts[0]) or not is_number(parts[2]) or parts[3] not in LOAN_STATUSES or parts[0] in loan_ids:
                print(f"Skipped a damaged line in loans.txt: {line}")
                continue
            loan_ids.append(parts[0])
            loans.append(Loan(int(parts[0]), parts[1], int(parts[2]), parts[3]))
        return loans

    # Saves all loans to loans.txt.
    def save_loans(self, loans):
        lines = []
        for loan in loans:
            lines.append(f"{loan.loan_id},{loan.username},{loan.amount},{loan.status}")
        self.write_lines(self.loans_file, lines)

    # Path of one client's history file, for example history/nino.txt
    def history_file(self, username):
        return os.path.join(self.history_folder, f"{username}.txt")

    # Adds one line to the end of a client's history file (the file is created the first time).
    def add_history(self, username, text):
        try:
            with open(self.history_file(username), "a", encoding="utf-8") as file:
                file.write(text + "\n")
        except OSError as error:
            raise StorageError(f"Cannot save the history of {username}: {error}")

    # Reads a client's history as a list of lines.
    def read_history(self, username):
        return self.read_lines(self.history_file(username))

    # Deletes a client's history file, used when the account is deleted.
    def delete_history(self, username):
        path = self.history_file(username)
        try:
            if os.path.exists(path):
                os.remove(path)
                return True
        except OSError as error:
            raise StorageError(f"Cannot delete {path}: {error}")
        return False
