# Automated tests for the ATM. Each test uses a temporary folder, so real data is never touched.

import os

import pytest

from bank import Bank
from models import Admin, ATMError, Client, InsufficientFundsError, StorageError, ValidationError
from storage import Storage


# A fresh bank with one admin and one client (nino, 500 GEL) for each test.
@pytest.fixture
def bank(tmp_path):
    bank = Bank(Storage(str(tmp_path)))
    bank.register("admin", "1357", "admin")
    nino = bank.register("nino", "2468")
    bank.deposit(nino, 500)
    return bank


def test_register_creates_client_and_admin(bank):
    assert isinstance(bank.find_user("nino"), Client)
    assert isinstance(bank.find_user("admin"), Admin)


@pytest.mark.parametrize("username", ["ab", "1nino", "nino beridze", "a" * 21])
def test_register_rejects_bad_usernames(bank, username):
    with pytest.raises(ValidationError):
        bank.register(username, "2468")


@pytest.mark.parametrize("pin", ["123", "12345", "12a4", ""])
def test_register_rejects_bad_pins(bank, pin):
    with pytest.raises(ValidationError):
        bank.register("giorgi", pin)


def test_register_rejects_taken_username(bank):
    with pytest.raises(ValidationError):
        bank.register("NINO", "8642")


def test_login(bank):
    assert bank.login(" Nino ", "2468").username == "nino"
    assert bank.login("nino", "0000") is None
    assert bank.login("ghost", "2468") is None


def test_pin_is_not_saved_as_plain_text(bank, tmp_path):
    with open(tmp_path / "accounts.txt", encoding="utf-8") as file:
        content = file.read()
    assert "2468" not in content
    assert "1357" not in content


def test_deposit_and_withdraw(bank):
    nino = bank.find_user("nino")
    assert bank.deposit(nino, 100) == 600
    assert bank.withdraw(nino, 60) == 540


@pytest.mark.parametrize("amount", [55, 0, -10])
def test_withdraw_rejects_bad_amounts(bank, amount):
    with pytest.raises(ValidationError):
        bank.withdraw(bank.find_user("nino"), amount)


def test_withdraw_more_than_balance(bank):
    nino = bank.find_user("nino")
    with pytest.raises(InsufficientFundsError):
        bank.withdraw(nino, 510)
    assert nino.balance == 500


def test_balance_cannot_be_changed_directly(bank):
    with pytest.raises(AttributeError):
        bank.find_user("nino").balance = 1_000_000


def test_each_user_type_has_its_own_menu(bank):
    assert "Withdraw" in bank.find_user("nino").get_menu()
    assert "Approve a loan" in bank.find_user("admin").get_menu()
    assert "Withdraw" not in bank.find_user("admin").get_menu()
    assert bank.find_user("nino").greeting() == "Hello, nino! Your balance is 500 GEL."


def test_data_survives_a_restart(bank, tmp_path):
    bank.withdraw(bank.find_user("nino"), 100)
    reopened = Bank(Storage(str(tmp_path)))
    assert reopened.find_user("nino").balance == 400
    assert reopened.login("admin", "1357") is not None


def test_history_file_is_created_and_appended(bank, tmp_path):
    bank.withdraw(bank.find_user("nino"), 50)
    lines = bank.storage.read_history("nino")
    assert os.path.exists(tmp_path / "history" / "nino.txt")
    assert len(lines) == 2
    assert "withdrawal 50 GEL, balance 450 GEL" in lines[1]


def test_loan_approved(bank):
    nino = bank.find_user("nino")
    loan = bank.request_loan(nino, 1000)
    assert [item.loan_id for item in bank.pending_loans()] == [loan.loan_id]
    bank.approve_loan(loan.loan_id)
    assert nino.balance == 1500
    assert bank.pending_loans() == []


def test_loan_rejected(bank):
    nino = bank.find_user("nino")
    loan = bank.request_loan(nino, 300)
    bank.reject_loan(loan.loan_id)
    assert nino.balance == 500
    assert loan.status == "rejected"


def test_only_one_waiting_loan_per_client(bank):
    nino = bank.find_user("nino")
    bank.request_loan(nino, 100)
    with pytest.raises(ATMError):
        bank.request_loan(nino, 200)


def test_unknown_loan_number(bank):
    with pytest.raises(ATMError):
        bank.approve_loan(99)


def test_delete_account_needs_zero_balance(bank):
    with pytest.raises(ATMError):
        bank.delete_account(bank.find_user("nino"))


def test_delete_account_removes_user_and_history_file(bank, tmp_path):
    nino = bank.find_user("nino")
    bank.withdraw(nino, 500)
    bank.delete_account(nino)
    assert bank.find_user("nino") is None
    assert not os.path.exists(tmp_path / "history" / "nino.txt")
    assert Bank(Storage(str(tmp_path))).find_user("nino") is None


def test_damaged_lines_are_skipped(tmp_path, capsys):
    with open(tmp_path / "accounts.txt", "w", encoding="utf-8") as file:
        file.write("this is not an account\nnino,client,abc,notanumber\n")
    bank = Bank(Storage(str(tmp_path)))
    assert bank.users == []
    assert "Skipped a damaged line" in capsys.readouterr().out


def test_files_with_odd_characters_do_not_crash(tmp_path, capsys):
    (tmp_path / "accounts.txt").write_bytes(
        b"nino,client,abc,\xc2\xb2\nana,client,abc,10\nboss,superuser,abc,10\nana,client,def,20\ngio,client,\xff\xfe,30\n"
    )
    (tmp_path / "loans.txt").write_text("²,nino,100,pending\n1,ana,100,lost\n2,ana,50,pending\n2,ana,60,pending\n", encoding="utf-8")
    bank = Bank(Storage(str(tmp_path)))
    assert [user.username for user in bank.users] == ["ana", "gio"]
    assert bank.find_user("ana").balance == 10
    assert [loan.loan_id for loan in bank.loans] == [2]
    assert capsys.readouterr().out.count("Skipped a damaged line") == 6


def test_unusable_data_folder_gives_a_clear_error(tmp_path):
    blocker = tmp_path / "blocker"
    blocker.write_text("this is a file, not a folder", encoding="utf-8")
    with pytest.raises(StorageError):
        Storage(str(blocker / "data"))


def test_failed_save_gives_a_clear_error(bank, tmp_path):
    os.remove(tmp_path / "accounts.txt")
    os.mkdir(tmp_path / "accounts.txt")
    with pytest.raises(StorageError):
        bank.deposit(bank.find_user("nino"), 10)
