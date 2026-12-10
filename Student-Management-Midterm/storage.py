# Reads, writes and deletes the students.txt file.

import os
import re

from models import STUDENT_TYPES, StorageError, StudentError

NUMBER_PATTERN = re.compile(r"^[0-9]+$")


# Everything that touches the file goes through this class.
class Storage:
    # Remembers where the file is and creates its folder if it is missing.
    def __init__(self, folder):
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError as error:
            raise StorageError(f"Cannot create the data folder {folder}: {error}")
        self.path = os.path.join(folder, "students.txt")

    # Loads students from the file, one per line: type,roll_number,name,grade
    def load(self):
        students = []
        roll_numbers = []
        if not os.path.exists(self.path):
            return students
        try:
            with open(self.path, "r", encoding="utf-8", errors="replace") as file:
                lines = file.readlines()
        except OSError as error:
            raise StorageError(f"Cannot read {self.path}: {error}")
        for line in lines:
            line = line.strip()
            if line == "":
                continue
            parts = line.split(",")
            if len(parts) != 4 or parts[0] not in STUDENT_TYPES or not NUMBER_PATTERN.match(parts[1]):
                print(f"Skipped a damaged line in students.txt: {line}")
                continue
            kind, roll_number, name, grade = parts
            roll_number = int(roll_number)
            if roll_number in roll_numbers:
                print(f"Skipped a duplicate roll number in students.txt: {line}")
                continue
            try:
                students.append(STUDENT_TYPES[kind](roll_number, name, grade))
                roll_numbers.append(roll_number)
            except StudentError:
                print(f"Skipped a damaged line in students.txt: {line}")
        return students

    # Saves all students to the file, replacing what was there before.
    def save(self, students):
        try:
            with open(self.path, "w", encoding="utf-8") as file:
                for student in students:
                    file.write(f"{student.kind},{student.roll_number},{student.name},{student.grade}\n")
        except OSError as error:
            raise StorageError(f"Cannot save {self.path}: {error}")

    # Deletes the file; returns True if there was a file to delete.
    def delete(self):
        try:
            if os.path.exists(self.path):
                os.remove(self.path)
                return True
        except OSError as error:
            raise StorageError(f"Cannot delete {self.path}: {error}")
        return False
