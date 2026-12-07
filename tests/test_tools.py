from datetime import date

import pytest

from agent.data import users_data
from agent.tools import (
    calculate_right_refund,
    check_current_date,
    get_user_purchase_history,
    issue_refund_ticket,
)

NO_HISTORY = {"status": "No purchase history found for the user"}


# --- get_user_purchase_history ---


def test_purchase_history_for_known_user():
    result = get_user_purchase_history.invoke({"username": "Aarav"})
    assert "book" in result and "pen" in result


def test_purchase_history_for_unknown_user():
    result = get_user_purchase_history.invoke({"username": "nobody"})
    assert result == NO_HISTORY


def test_purchase_history_empty_username():
    assert get_user_purchase_history.invoke({"username": ""}) == NO_HISTORY


def test_purchase_history_is_case_sensitive():
    assert get_user_purchase_history.invoke({"username": "AARAV"}) == NO_HISTORY


def test_purchase_history_returns_prices_and_dates():
    result = get_user_purchase_history.invoke({"username": "Aarav"})
    assert result["book"] == {"price": 23, "date": "2026-10-5"}
    assert result["pen"] == {"price": 7, "date": "2026-10-3"}


@pytest.mark.parametrize("username", list(users_data))
def test_purchase_history_matches_data_for_every_user(username):
    assert get_user_purchase_history.invoke({"username": username}) == users_data[username]


@pytest.mark.parametrize("username", list(users_data))
def test_every_purchase_has_price_and_date(username):
    for item, details in users_data[username].items():
        assert isinstance(details["price"], (int, float)) and details["price"] > 0, item
        assert details["date"], item


# --- calculate_right_refund ---


def test_calculate_right_refund_sums_requested_items():
    result = calculate_right_refund.invoke(
        {"username": "Aarav", "purchase_items": [{"name": "book"}]}
    )
    assert "23" in result


def test_calculate_right_refund_multiple_items():
    result = calculate_right_refund.invoke(
        {
            "username": "Aarav",
            "purchase_items": [{"name": "book"}, {"name": "pen"}],
        }
    )
    assert result == "The right refund amount for the user is 30"


def test_calculate_right_refund_all_items_for_user_with_three_purchases():
    result = calculate_right_refund.invoke(
        {
            "username": "Ananya",
            "purchase_items": [
                {"name": "backpack"},
                {"name": "water_bottle"},
                {"name": "lunch_box"},
            ],
        }
    )
    assert result == "The right refund amount for the user is 77"


def test_calculate_right_refund_ignores_items_not_purchased():
    result = calculate_right_refund.invoke(
        {
            "username": "Aarav",
            "purchase_items": [{"name": "book"}, {"name": "laptop"}],
        }
    )
    assert result == "The right refund amount for the user is 23"


def test_calculate_right_refund_item_belonging_to_other_user():
    result = calculate_right_refund.invoke(
        {"username": "Aarav", "purchase_items": [{"name": "notebook"}]}
    )
    assert result == "The right refund amount for the user is 0"


def test_calculate_right_refund_empty_items():
    result = calculate_right_refund.invoke(
        {"username": "Aarav", "purchase_items": []}
    )
    assert result == "The right refund amount for the user is 0"


def test_calculate_right_refund_unknown_user():
    result = calculate_right_refund.invoke(
        {"username": "nobody", "purchase_items": [{"name": "book"}]}
    )
    assert result == NO_HISTORY


def test_calculate_right_refund_duplicate_items_are_counted_each_time():
    result = calculate_right_refund.invoke(
        {
            "username": "Vikram",
            "purchase_items": [{"name": "eraser"}, {"name": "eraser"}],
        }
    )
    assert result == "The right refund amount for the user is 4"


def test_calculate_right_refund_rejects_item_without_name():
    with pytest.raises(Exception):
        calculate_right_refund.invoke(
            {"username": "Aarav", "purchase_items": [{}]}
        )


# --- issue_refund_ticket ---


def test_issue_refund_ticket():
    result = issue_refund_ticket.invoke({"username": "Aarav", "refund_amount": 100})
    assert "Aarav" in result


def test_issue_refund_ticket_includes_amount_and_success_message():
    result = issue_refund_ticket.invoke({"username": "Priya", "refund_amount": 12.5})
    assert "12.5" in result
    assert "Priya" in result
    assert "issued successfully" in result


def test_issue_refund_ticket_zero_amount():
    result = issue_refund_ticket.invoke({"username": "Aarav", "refund_amount": 0})
    assert "Aarav" in result


def test_issue_refund_ticket_requires_amount():
    with pytest.raises(Exception):
        issue_refund_ticket.invoke({"username": "Aarav"})


# --- check_current_date ---


def test_check_current_date():
    assert "Aarav" in check_current_date.invoke({"username": "Aarav"})


def test_check_current_date_returns_today():
    result = check_current_date.invoke({"username": "Aarav"})
    assert str(date.today()) in result


def test_check_current_date_uses_mocked_date(monkeypatch):
    import agent.tools as tools

    class FakeDate(date):
        @classmethod
        def today(cls):
            return date(2026, 1, 2)

    monkeypatch.setattr(tools, "date", FakeDate)
    result = check_current_date.invoke({"username": "Priya"})
    assert result == "The current date is 2026-01-02 for the user Priya"


def test_check_current_date_requires_username():
    with pytest.raises(Exception):
        check_current_date.invoke({})
