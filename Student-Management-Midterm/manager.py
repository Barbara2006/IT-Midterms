# The student manager: every operation on the list of students lives here.

import re

from models import STUDENT_TYPES, StudentNotFoundError, ValidationError

ROLL_NUMBER_PATTERN = re.compile(r"^[0-9]{1,9}$")


# Used by sorted(): students are put in order by their roll number.
def roll_number_of(student):
    return student.roll_number


# Holds the list of students and keeps the file up to date after every change.
class StudentManager:
    # Loads the students from the file when the program starts.
    def __init__(self, storage):
        self.storage = storage
        self.students = storage.load()

    # Checks a roll number typed as text and returns it as a whole number.
    def parse_roll_number(self, text):
        text = text.strip()
        if not ROLL_NUMBER_PATTERN.match(text) or int(text) <= 0:
            raise ValidationError("Roll number must be a whole number greater than 0.")
        return int(text)

    # Checks a typed roll number and makes sure no other student already has it.
    def parse_new_roll_number(self, text):
        roll_number = self.parse_roll_number(text)
        if self.is_taken(roll_number):
            raise ValidationError(f"Roll number {roll_number} is already taken.")
        return roll_number

    # Finds a student by roll number, or raises an error if there is none.
    def find(self, roll_number):
        for student in self.students:
            if student.roll_number == roll_number:
                return student
        raise StudentNotFoundError(f"There is no student with roll number {roll_number}.")

    # Checks a typed roll number and finds that student.
    def find_typed(self, text):
        return self.find(self.parse_roll_number(text))

    # True if a roll number is already used by another student.
    def is_taken(self, roll_number):
        for student in self.students:
            if student.roll_number == roll_number:
                return True
        return False

    # Creates a new student object, adds it to the list and saves the file.
    def add(self, roll_number, name, grade, kind="bachelor"):
        if self.is_taken(roll_number):
            raise ValidationError(f"Roll number {roll_number} is already taken.")
        student = STUDENT_TYPES[kind](roll_number, name, grade)
        self.students.append(student)
        self.storage.save(self.students)
        return student

    # Returns the students sorted by roll number.
    def all_students(self):
        return sorted(self.students, key=roll_number_of)

    # Changes one student's grade and saves the file; returns the old grade.
    def update_grade(self, roll_number, grade):
        student = self.find(roll_number)
        old_grade = student.grade
        student.set_grade(grade)
        if student.grade != old_grade:
            self.storage.save(self.students)
        return old_grade

    # Removes one student from the list and saves the file.
    def remove(self, roll_number):
        student = self.find(roll_number)
        self.students.remove(student)
        self.storage.save(self.students)
        return student

    # Removes every student and deletes the file.
    def clear(self):
        self.students = []
        return self.storage.delete()
