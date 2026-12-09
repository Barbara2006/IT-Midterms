# The console menu of the student system: it asks questions, calls the manager and prints the answers.

import os

from manager import StudentManager
from models import StudentError, clean_grade, clean_name
from storage import Storage

DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
MAX_ATTEMPTS = 3
SAMPLE_STUDENTS = [
    (1, "Nino Beridze", "A", "bachelor"),
    (2, "Giorgi Kapanadze", "C", "bachelor"),
    (3, "Ana Tsiklauri", "B", "master"),
    (4, "Davit Gelashvili", "E", "master"),
]


# Asks a question up to 3 times; check() turns the answer into a valid value or raises an error.
def ask(prompt, check):
    for attempt in range(MAX_ATTEMPTS):
        try:
            return check(input(prompt))
        except StudentError as error:
            print(f"  {error}")
    else:
        raise StudentError("Too many invalid answers, back to the menu.")


# Asks a yes/no question and returns True for yes.
def ask_yes_no(prompt):
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer y or n.")


# Prints the column titles and one line per student.
def print_students(students):
    print(f"{'Roll':<6} {'Name':<25} {'Grade':<6} {'Type':<9} Status")
    print("-" * 60)
    for student in students:
        print(student.details())


# Menu 1: asks for the type, name, roll number and grade, then adds the student.
def add_student(manager):
    kinds = {"": "bachelor", "1": "bachelor", "2": "master"}

    # Turns 1, 2 or Enter into a student type.
    def check_kind(text):
        if text.strip() not in kinds:
            raise StudentError("Type 1 for bachelor or 2 for master.")
        return kinds[text.strip()]

    # Accepts a roll number only if no other student has it.
    def check_new_roll_number(text):
        roll_number = manager.parse_roll_number(text)
        if manager.is_taken(roll_number):
            raise StudentError(f"Roll number {roll_number} is already taken.")
        return roll_number

    kind = ask("Type [1=bachelor, 2=master] (Enter = bachelor): ", check_kind)
    name = ask("Name: ", clean_name)
    roll_number = ask("Roll number: ", check_new_roll_number)
    grade = ask("Grade (A-F): ", clean_grade)
    student = manager.add(roll_number, name, grade, kind)
    print(f"Added: {student.name}, roll number {student.roll_number}, grade {student.grade}.")


# Menu 2: shows every student's details.
def view_all(manager):
    students = manager.all_students()
    if not students:
        print("No students yet. Use option 1 to add one.")
        return
    print_students(students)
    print(f"{len(students)} student(s).")


# Menu 3: asks for a roll number and shows that student's details.
def search_by_roll_number(manager):
    student = ask("Roll number: ", lambda text: manager.find(manager.parse_roll_number(text)))
    print_students([student])


# Menu 4: asks for a roll number and a new grade, then updates it.
def update_grade(manager):
    student = ask("Roll number: ", lambda text: manager.find(manager.parse_roll_number(text)))
    print(f"Current grade of {student.name}: {student.grade}")
    grade = ask("New grade (A-F): ", clean_grade)
    old_grade = manager.update_grade(student.roll_number, grade)
    if old_grade == student.grade:
        print(f"{student.name} already has grade {student.grade}, nothing changed.")
    else:
        print(f"Grade updated: {old_grade} -> {student.grade}. Status: {student.status()}")


# Menu 5: removes one student after asking for confirmation.
def remove_student(manager):
    student = ask("Roll number: ", lambda text: manager.find(manager.parse_roll_number(text)))
    if ask_yes_no(f"Remove {student.name}?"):
        manager.remove(student.roll_number)
        print(f"{student.name} was removed.")
    else:
        print("Nothing was removed.")


# Menu 6: removes every student and deletes the students.txt file.
def delete_all(manager):
    if ask_yes_no("Delete ALL students and the students.txt file?"):
        manager.clear()
        print("All students were removed and students.txt was deleted.")
    else:
        print("Nothing was deleted.")


MENU = {
    "1": ("Add new student", add_student),
    "2": ("View all students", view_all),
    "3": ("Search student by roll number", search_by_roll_number),
    "4": ("Update student grade", update_grade),
    "5": ("Remove a student", remove_student),
    "6": ("Delete all students", delete_all),
}


# Offers a few sample students the first time, so the program can be tried right away.
def offer_sample_students(manager):
    if manager.students:
        return
    print("There are no students yet.")
    if ask_yes_no(f"Load {len(SAMPLE_STUDENTS)} sample students?"):
        try:
            for roll_number, name, grade, kind in SAMPLE_STUDENTS:
                manager.add(roll_number, name, grade, kind)
        except StudentError as error:
            print(f"Error: {error}")
            return
        print(f"Loaded {len(SAMPLE_STUDENTS)} sample students.")


# Starts the program and shows the menu until the user chooses Exit.
def main():
    try:
        manager = StudentManager(Storage(DATA_FOLDER))
    except StudentError as error:
        print(f"The program cannot start: {error}")
        return
    offer_sample_students(manager)
    while True:
        print("\n===== STUDENT MANAGEMENT SYSTEM =====")
        for key, (label, _) in MENU.items():
            print(f"  {key}. {label}")
        print("  0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice not in MENU:
            print("Unknown option, please choose a number from the menu.")
            continue
        label, action = MENU[choice]
        print(f"\n--- {label} ---")
        try:
            action(manager)
        except StudentError as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
