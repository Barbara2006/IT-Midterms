# Automated tests for the student system. Each test uses a temporary folder, so real data is never touched.

import os

import pytest

from manager import StudentManager
from models import (
    BachelorStudent,
    MasterStudent,
    StorageError,
    Student,
    StudentNotFoundError,
    ValidationError,
    clean_grade,
    clean_name,
)
from storage import Storage


# A fresh manager with two students for each test.
@pytest.fixture
def manager(tmp_path):
    manager = StudentManager(Storage(str(tmp_path)))
    manager.add(1, "Nino Beridze", "A")
    manager.add(2, "Ana Tsiklauri", "E", "master")
    return manager


def test_student_has_name_roll_number_and_grade():
    student = BachelorStudent(5, "nino beridze", "b")
    assert student.name == "Nino Beridze"
    assert student.roll_number == 5
    assert student.grade == "B"
    assert isinstance(student.name, str)
    assert isinstance(student.roll_number, int)
    assert len(student.grade) == 1


@pytest.mark.parametrize("name, expected", [("  zurab   ninua ", "Zurab Ninua"), ("ნინო ბერიძე", "ნინო ბერიძე")])
def test_clean_name(name, expected):
    assert clean_name(name) == expected


@pytest.mark.parametrize("name", ["", "A", "N1no", "Nino,Beridze", "x" * 51])
def test_bad_names_are_rejected(name):
    with pytest.raises(ValidationError):
        clean_name(name)


@pytest.mark.parametrize("grade", ["G", "AB", "", "5", "a+"])
def test_bad_grades_are_rejected(grade):
    with pytest.raises(ValidationError):
        clean_grade(grade)


def test_grade_is_private_and_changed_only_by_set_grade():
    student = BachelorStudent(1, "Nino Beridze", "A")
    with pytest.raises(AttributeError):
        student.grade = "F"
    with pytest.raises(AttributeError):
        student.roll_number = 99
    with pytest.raises(ValidationError):
        student.set_grade("Z")
    assert student.grade == "A"


def test_inheritance():
    assert isinstance(BachelorStudent(1, "Nino Beridze", "A"), Student)
    assert isinstance(MasterStudent(2, "Ana Tsiklauri", "A"), Student)


@pytest.mark.parametrize(
    "student_class, grade, status",
    [
        (BachelorStudent, "E", "Passing"),
        (BachelorStudent, "F", "Failing"),
        (MasterStudent, "D", "Passing"),
        (MasterStudent, "E", "Failing (master students need D or better)"),
    ],
)
def test_status_is_different_for_each_type(student_class, grade, status):
    assert student_class(1, "Nino Beridze", grade).status() == status


def test_add_and_find(manager):
    student = manager.add(3, "Zurab Ninua", "c")
    assert manager.find(3) is student
    assert len(manager.students) == 3


def test_duplicate_roll_number_is_rejected(manager):
    with pytest.raises(ValidationError):
        manager.add(1, "Zurab Ninua", "C")
    assert len(manager.students) == 2


def test_missing_student(manager):
    with pytest.raises(StudentNotFoundError):
        manager.find(99)


@pytest.mark.parametrize("text, expected", [("7", 7), (" 12 ", 12)])
def test_parse_roll_number(manager, text, expected):
    assert manager.parse_roll_number(text) == expected


@pytest.mark.parametrize("text", ["0", "-3", "abc", "", "1.5"])
def test_bad_roll_numbers(manager, text):
    with pytest.raises(ValidationError):
        manager.parse_roll_number(text)


def test_all_students_sorted_by_roll_number(manager):
    manager.add(10, "Zurab Ninua", "C")
    manager.add(5, "Luka Lomidze", "D")
    assert [student.roll_number for student in manager.all_students()] == [1, 2, 5, 10]


def test_update_grade(manager):
    assert manager.update_grade(2, "d") == "E"
    assert manager.find(2).grade == "D"
    assert manager.find(2).status() == "Passing"


def test_data_survives_a_restart(manager, tmp_path):
    manager.update_grade(1, "B")
    reopened = StudentManager(Storage(str(tmp_path)))
    assert reopened.find(1).grade == "B"
    assert isinstance(reopened.find(2), MasterStudent)


def test_file_is_created_and_edited(manager, tmp_path):
    path = tmp_path / "students.txt"
    assert path.read_text(encoding="utf-8").splitlines() == ["bachelor,1,Nino Beridze,A", "master,2,Ana Tsiklauri,E"]
    manager.update_grade(2, "C")
    assert "master,2,Ana Tsiklauri,C" in path.read_text(encoding="utf-8")


def test_remove_student(manager):
    manager.remove(1)
    with pytest.raises(StudentNotFoundError):
        manager.find(1)


def test_clear_deletes_the_file(manager, tmp_path):
    assert manager.clear() is True
    assert manager.students == []
    assert not os.path.exists(tmp_path / "students.txt")
    assert manager.clear() is False


def test_damaged_lines_are_skipped(tmp_path, capsys):
    (tmp_path / "students.txt").write_text(
        "bachelor,1,Nino Beridze,A\nnot a student\nmaster,x,Ana,B\nbachelor,3,N1no,A\n", encoding="utf-8"
    )
    manager = StudentManager(Storage(str(tmp_path)))
    assert [student.roll_number for student in manager.students] == [1]
    assert capsys.readouterr().out.count("Skipped a damaged line") == 3


@pytest.mark.parametrize("text", ["²", "٣", "1_000", "1234567890"])
def test_unusual_digits_are_not_roll_numbers(manager, text):
    with pytest.raises(ValidationError):
        manager.parse_roll_number(text)


@pytest.mark.parametrize("name, expected", [("salome o'neill", "Salome O'Neill"), ("mary-jane smith", "Mary-Jane Smith")])
def test_names_with_apostrophes_and_hyphens(name, expected):
    assert clean_name(name) == expected


def test_same_grade_does_not_save(manager, tmp_path):
    path = tmp_path / "students.txt"
    before = path.stat().st_mtime_ns
    assert manager.update_grade(1, "a") == "A"
    assert path.stat().st_mtime_ns == before


def test_odd_files_do_not_crash(tmp_path, capsys):
    (tmp_path / "students.txt").write_bytes(
        b"bachelor,1,Nino,A\nbachelor,1,Ana,B\nbachelor,\xc2\xb2,Gio,C\nbachelor,4,Luka\xff,D\n"
    )
    manager = StudentManager(Storage(str(tmp_path)))
    assert [student.name for student in manager.students] == ["Nino"]
    assert capsys.readouterr().out.count("Skipped a damaged line") == 3


def test_unusable_data_folder_gives_a_clear_error(tmp_path):
    blocker = tmp_path / "blocker"
    blocker.write_text("this is a file, not a folder", encoding="utf-8")
    with pytest.raises(StorageError):
        Storage(str(blocker / "data"))


def test_failed_save_gives_a_clear_error(manager, tmp_path):
    os.remove(tmp_path / "students.txt")
    os.mkdir(tmp_path / "students.txt")
    with pytest.raises(StorageError):
        manager.add(9, "Zurab Ninua", "B")
