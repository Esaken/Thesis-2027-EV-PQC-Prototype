from pathlib import Path

from experiments.authorization_demo import run_authorization_demo


def test_registered_and_unregistered_ev_authorization():
    repo_root = Path(__file__).resolve().parents[1]
    expected = [
        ("EV-001", "accepted"),
        ("EV-002", "rejected"),
    ]

    client_decisions, csv_rows = run_authorization_demo(repo_root)

    assert list(client_decisions.items()) == expected
    assert [(row["ev_id"], row["status"]) for row in csv_rows] == expected