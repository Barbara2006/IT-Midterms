# Classes of the student system: errors and the student types.

import re

NAME_PATTERN = re.compile(r"^[A-Za-zა-ჰ]+([ '\-][A-Za-zა-ჰ]+)*$")
GRADE_PATTERN = re.compile(r"^[A-F]$")


# Base class for every error the program shows to the user.
class StudentError(Exception):
    pass


# Raised when typed data is in the wrong format.
class ValidationError(StudentError):
    pass


# Raised when the students.txt file cannot be read or saved.
class StorageError(StudentError):
    pass


# Raised when no student has the given roll number.
class StudentNotFoundError(StudentError):
    pass


# Checks a name and returns it tidied up, for example "nino  beridze" -> "Nino Beridze".
# Only Latin letters get a capital first letter; Georgian has no capital letters.
def clean_name(name):
    name = " ".join(name.split())
    result = ""
    previous = " "
    for letter in name:
        if previous in " '-" and "a" <= letter <= "z":
            result += letter.upper()
        else:
            result += letter
        previous = letter
    name = result
    if not 2 <= len(name) <= 50 or not NAME_PATTERN.match(name):
        raise ValidationError("Name must be 2-50 letters, spaces, hyphens or apostrophes, for example: Nino Beridze.")
    return name


# Checks a grade and returns it as one capital letter from A to F.
def clean_grade(grade):
    grade = grade.strip().upper()
    if not GRADE_PATTERN.match(grade):
        raise ValidationError("Grade must be one letter from A to F.")
    return grade


# Common parent of all student types: name, roll number and grade.
class Student:
    kind = "student"
    lowest_passing_grade = "E"

    def __init__(self, roll_number, name, grade):
        self.__roll_number = roll_number
        self.__name = clean_name(name)
        self.__grade = clean_grade(grade)

    # The roll number can be read but never changed.
    @property
    def roll_number(self):
        return self.__roll_number

    # The name can be read but not changed from outside the class.
    @property
    def name(self):
        return self.__name

    # The grade can be read; set_grade is the only way to change it.
    @property
    def grade(self):
        return self.__grade

    # Changes the grade after checking it.
    def set_grade(self, grade):
        self.__grade = clean_grade(grade)

    # True when the grade is the lowest passing grade or better (A is best).
    def is_passing(self):
        return self.grade <= self.lowest_passing_grade

    # Short text about whether the student passes (overridden by MasterStudent).
    def status(self):
        return "Passing" if self.is_passing() else "Failing"

    # One line with all the student's details, used by "View all students".
    def details(self):
        return f"{self.roll_number:<6} {self.name:<25} {self.grade:<6} {self.kind:<9} {self.status()}"


# A bachelor student: passes with E or better.
class BachelorStudent(Student):
    kind = "bachelor"


# A master student: needs D or better to pass, and shows that in the status.
class MasterStudent(Student):
    kind = "master"
    lowest_passing_grade = "D"

    # Overrides the parent: tells the master student which grade is needed.
    def status(self):
        if self.is_passing():
            return "Passing"
        return "Failing (master students need D or better)"


STUDENT_TYPES = {"bachelor": BachelorStudent, "master": MasterStudent}
