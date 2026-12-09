# ATM

A console ATM written in Python. Clients register, log in with a PIN, check their balance, deposit and withdraw money, and ask for loans. An admin approves or rejects the loans. All data is kept in text files.

Midterm project for the *Programming on Python* course (Backend, first stage).

## How to run

You need Python 3.10 or newer.

```bash
python main.py
```

On the first start the ATM offers two demo accounts:

| Role | Username | PIN |
|---|---|---|
| admin | `admin` | `1357` |
| client | `nino` | `2468` (balance 500 GEL) |

## How to test

```bash
pip install -r requirements.txt
python -m pytest
```

The tests use temporary folders, so they never touch the real `data/` folder.

## Assignment requirements

| Requirement | Where |
|---|---|
| Registration | `register_screen` in `main.py`, `Bank.register` in `bank.py` |
| Login | `login_screen` in `main.py`: 3 PIN attempts |
| Check balance, deposit, withdraw | client menu; `Bank.deposit` and `Bank.withdraw`; rules in `Client` (`models.py`) |
| User data in a text file | `data/accounts.txt`, one line per user |
| Extra: loan request and admin approval, client and admin roles | client menu *Request a loan*; admin menu *Approve / Reject a loan* |
| 2.1.1 Different types of variables | `int` balance and amounts, `str` names and PINs, `bool` answers, `list`, `dict` |
| 2.1.2 Conditions and loops | the menus (`while`), searching users (`for`), PIN attempts (`for ... else`) |
| 2.1.3 Arrays | `bank.users` and `bank.loans` are lists |
| 2.1.4 User-defined functions | every menu action in `main.py`, `ask_amount`, `ask_yes_no` |
| 2.1.5 Creating, editing and deleting files | `accounts.txt` and `loans.txt` are created and rewritten; `history/<user>.txt` is appended to; it is deleted when the account is deleted (`Storage.delete_history`) |
| 2.1.6 Inheritance, encapsulation, polymorphism | `Client` and `Admin` inherit from `User`; the PIN hash and balance are private (`__pin_hash`, `__balance`); `get_menu()` and `greeting()` are different for each user type |
| 2.1.7 Comments | every file, class and function has a short comment |
| Validation and error handling | RegEx for username and PIN (`bank.py`), own exceptions (`ATMError`, `ValidationError`, `InsufficientFundsError`), `try/except` in the menus |

## Files

```text
main.py       the menus: ask, call the bank, print
bank.py       every ATM operation and its rules
models.py     User, Client, Admin, Loan and the error classes
storage.py    reading and writing the text files
tests/        pytest tests
data/         created on the first run
  accounts.txt       username,role,pin_hash,balance
  loans.txt          id,username,amount,status
  history/nino.txt   one line per transaction
```

The PIN is never saved as the digits, only as a SHA-256 hash. Withdrawals must be multiples of 10 GEL, because the ATM gives out 10 GEL notes.
