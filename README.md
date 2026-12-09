# IT-Midterms

Midterm projects for the *Programming on Python* course (Backend, first stage).

| Project | What it is |
|---|---|
| [Student-Management-Midterm](Student-Management-Midterm) | A console application for managing students: add, view all, search by roll number, update a grade. Students are saved in a text file. |
| [ATM-Midterm](ATM-Midterm) | A console ATM: register, log in, check the balance, deposit, withdraw, request a loan. An admin approves loans. Accounts are saved in text files. |

Both projects use object-oriented programming (inheritance, encapsulation, polymorphism), input validation with RegEx, their own exception classes, text files that are created, edited and deleted, and pytest tests.

## How to run

You need Python 3.10 or newer.

```bash
cd Student-Management-Midterm
python main.py
```

```bash
cd ATM-Midterm
python main.py
```

## How to test

```bash
pip install pytest
cd Student-Management-Midterm
python -m pytest
cd ../ATM-Midterm
python -m pytest
```

Each project has its own README with the full requirement list and where each requirement is met in the code.
