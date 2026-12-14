from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from httpx2 import Response

from app.infrastructure.clock.fixed import FixedClock


def register_book(client: TestClient, copies: int = 5) -> str:
    body = {
        "title": "Dom Casmurro",
        "author": "Machado de Assis",
        "isbn": "9788535910667",
        "total_copies": copies,
    }
    book_id: str = client.post("/books", json=body).json()["id"]
    return book_id


def register_member(client: TestClient, name: str = "Ana") -> str:
    body = {"name": name, "email": "membro@example.com"}
    member_id: str = client.post("/members", json=body).json()["id"]
    return member_id


def lend(client: TestClient, book_id: str, member_id: str) -> Response:
    return client.post("/loans", json={"book_id": book_id, "member_id": member_id})


def available_copies(client: TestClient, book_id: str) -> int:
    copies: int = client.get(f"/books/{book_id}").json()["available_copies"]
    return copies


def test_full_flow(client: TestClient, clock: FixedClock) -> None:
    """Cadastrar livro -> cadastrar membro -> emprestar -> devolver."""
    book_id, member_id = register_book(client, copies=2), register_member(client)

    response = lend(client, book_id, member_id)
    assert response.status_code == 201
    loan = response.json()
    assert loan == {
        "id": loan["id"],
        "book_id": book_id,
        "member_id": member_id,
        "loan_date": "2026-01-20",
        "due_date": "2026-02-03",
        "return_date": None,
    }
    assert available_copies(client, book_id) == 1
    assert client.get(f"/members/{member_id}/loans").json() == [loan]

    clock.advance(days=2)
    response = client.post(f"/loans/{loan['id']}/return")
    assert response.status_code == 200
    assert response.json() == {**loan, "return_date": "2026-01-22"}
    assert available_copies(client, book_id) == 2
    assert client.get(f"/members/{member_id}/loans").json() == []

    assert client.post(f"/loans/{loan['id']}/return").status_code == 409


def test_overdue_loans(client: TestClient, clock: FixedClock) -> None:
    book_id, member_id = register_book(client), register_member(client)
    loan = lend(client, book_id, member_id).json()

    clock.advance(days=14)
    assert client.get("/loans/overdue").json() == []

    clock.advance(days=1)
    assert client.get("/loans/overdue").json() == [loan]
    assert lend(client, book_id, member_id).status_code == 409


def test_unavailable_book_is_409(client: TestClient) -> None:
    book_id, member_id = register_book(client, copies=0), register_member(client)

    response = lend(client, book_id, member_id)

    assert response.status_code == 409
    assert "Dom Casmurro" in response.json()["detail"]


def test_loan_limit_is_409(client: TestClient) -> None:
    book_id, member_id = register_book(client), register_member(client)

    statuses = [lend(client, book_id, member_id).status_code for _ in range(4)]

    assert statuses == [201, 201, 201, 409]
    assert available_copies(client, book_id) == 2


def test_inactive_member_is_409(client: TestClient) -> None:
    book_id, member_id = register_book(client), register_member(client)
    client.patch(f"/members/{member_id}/deactivate")

    assert lend(client, book_id, member_id).status_code == 409


def test_total_below_lent_copies_is_409(client: TestClient) -> None:
    book_id, member_id = register_book(client), register_member(client)
    lend(client, book_id, member_id)

    assert client.patch(f"/books/{book_id}", json={"total_copies": 0}).status_code == 409


def test_unknown_ids_are_404(client: TestClient) -> None:
    book_id, member_id = register_book(client), register_member(client)

    assert lend(client, "nao-existe", member_id).status_code == 404
    assert lend(client, book_id, "nao-existe").status_code == 404
    assert client.post("/loans/nao-existe/return").status_code == 404


def test_simultaneous_requests_cannot_lend_the_same_copy(client: TestClient) -> None:
    book_id = register_book(client, copies=1)
    members = [register_member(client, f"Membro {n}") for n in range(8)]

    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda member: lend(client, book_id, member), members))

    assert sorted(r.status_code for r in responses) == [201] + [409] * 7
    assert available_copies(client, book_id) == 0
