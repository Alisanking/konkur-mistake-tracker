import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "DATABASE": str(tmp_path / "test.db"),
        }
    )
    return app.test_client()


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Konkur Mistake Tracker" in response.data


def test_add_review_and_export_mistake(client):
    response = client.post(
        "/add",
        data={
            "subject": "Chemistry",
            "topic": "Chemical equilibrium",
            "question": "Mock test 12, question 8",
            "reason": "Careless mistake",
            "correct_idea": "Check the stoichiometric coefficients first.",
            "review_date": "2027-01-10",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Chemical equilibrium" in response.data

    response = client.post("/mistakes/1/toggle-reviewed", follow_redirects=True)
    assert response.status_code == 200
    assert b"Reopen" in response.data

    response = client.get("/export.csv")
    assert response.status_code == 200
    assert b"Chemical equilibrium" in response.data


def test_invalid_subject_is_rejected(client):
    response = client.post(
        "/add",
        data={
            "subject": "Alchemy",
            "topic": "Gold",
            "reason": "Other",
            "review_date": "2027-01-10",
        },
        follow_redirects=True,
    )
    assert b"Please choose a valid subject" in response.data
