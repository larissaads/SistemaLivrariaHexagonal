from fastapi.testclient import TestClient

MEMBER = {"name": "Ana", "email": "ana@example.com"}


def test_register_list_and_deactivate(client: TestClient) -> None:
    response = client.post("/members", json=MEMBER)
    assert response.status_code == 201
    member = response.json()
    assert member == {**MEMBER, "id": member["id"], "active": True}

    response = client.patch(f"/members/{member['id']}/deactivate")
    assert response.status_code == 200
    assert client.get("/members").json() == [{**member, "active": False}]


def test_unknown_member_is_404(client: TestClient) -> None:
    assert client.patch("/members/nao-existe/deactivate").status_code == 404
    assert client.get("/members/nao-existe/loans").status_code == 404


def test_invalid_email_is_422(client: TestClient) -> None:
    assert client.post("/members", json={**MEMBER, "email": "ana"}).status_code == 422
