# Student Management System

A console application in Python for managing students with object-oriented programming. Every student has a name, a roll number and a grade. Students are saved in a text file, so they are still there after the program is closed.

Midterm project for the *Programming on Python* course (Backend, first stage).

## How to run

You need Python 3.10 or newer.

```bash
python main.py
```

On the first start the program offers to load 4 sample students.

## How to test

```bash
pip install -r requirements.txt
python -m pytest
```

The tests use temporary folders, so they never touch the real `data/` folder.

## Menu

```text
===== STUDENT MANAGEMENT SYSTEM =====
  1. Add new student
  2. View all students
  3. Search student by roll number
  4. Update student grade
  5. Remove a student
  6. Delete all students
  0. Exit
```

## Assignment requirements

| Requirement | Where |
|---|---|
| Student class with Name (string), Roll Number (int), Grade (char) | `Student` in `models.py`: `name`, `roll_number`, `grade` (always one letter A-F) |
| Console application | `main.py` |
| Menu: add, view all, search by roll number, update grade, exit | options 1, 2, 3, 4 and 0 in `main.py` |
| Add: ask for name, roll number and grade, create an object, add it to the list | `add_student` in `main.py`, `StudentManager.add` puts it in the `students` list |
| View all students | `view_all` |
| Search by roll number | `search_by_roll_number`, `StudentManager.find` |
| Update a student's grade | `update_grade`, `Student.set_grade` |
| Encapsulation | name, roll number and grade are private (`__name`, `__roll_number`, `__grade`); the grade changes only through `set_grade`, which checks it |
| Inheritance | `BachelorStudent` and `MasterStudent` inherit from `Student` |
| Polymorphism | `status()`: a bachelor passes with E or better, a master needs D, and `MasterStudent` overrides `status()` to say so |
| Input validation | RegEx for name and grade (`models.py`), roll number checks (`manager.py`); every question is asked again up to 3 times |

## General midterm criteria

| Criterion | Where |
|---|---|
| 2.1.1 Different types of variables | `int` roll number, `str` name and grade, `bool` answers, `list`, `dict`, `tuple` |
| 2.1.2 Conditions and loops | the menu (`while`), searching (`for`), asking again up to 3 times (`for`) |
| 2.1.3 Arrays | `manager.students` is a list |
| 2.1.4 User-defined functions | every menu action in `main.py`, `ask`, `ask_yes_no`, `clean_name`, `clean_grade` |
| 2.1.5 Creating, editing and deleting files | `students.txt` is created and rewritten after every change (`Storage.save`); option 6 deletes it (`Storage.delete`) |
| 2.1.6 Inheritance, encapsulation, polymorphism | see the table above |
| 2.1.7 Comments | every file, class and function has a short comment |

## Files

```text
main.py       the menu: ask, call the manager, print
manager.py    the list of students and every operation on it
models.py     Student, BachelorStudent, MasterStudent and the error classes
storage.py    reading, writing and deleting students.txt
tests/        pytest tests
data/         created on the first run
  students.txt    type,roll_number,name,grade
```
