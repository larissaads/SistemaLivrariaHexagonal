from typing import Any

import pytest
from fastapi.testclient import TestClient

BOOK = {
    "title": "Dom Casmurro",
    "author": "Machado de Assis",
    "isbn": "978-85-359-1066-7",
    "total_copies": 2,
}


def test_register_get_and_list(client: TestClient) -> None:
    response = client.post("/books", json=BOOK)

    assert response.status_code == 201
    book = response.json()
    assert book == {**BOOK, "id": book["id"], "isbn": "9788535910667", "available_copies": 2}
    assert client.get(f"/books/{book['id']}").json() == book
    assert client.get("/books").json() == [book]


def test_update_copies(client: TestClient) -> None:
    book_id = client.post("/books", json=BOOK).json()["id"]

    response = client.patch(f"/books/{book_id}", json={"total_copies": 5})

    assert response.status_code == 200
    assert response.json()["available_copies"] == 5
    assert client.get(f"/books/{book_id}").json()["total_copies"] == 5


def test_unknown_book_is_404(client: TestClient) -> None:
    assert client.get("/books/nao-existe").status_code == 404
    assert client.patch("/books/nao-existe", json={"total_copies": 1}).status_code == 404


def test_duplicate_isbn_is_409(client: TestClient) -> None:
    client.post("/books", json=BOOK)

    response = client.post("/books", json=BOOK)

    assert response.status_code == 409
    assert "9788535910667" in response.json()["detail"]


@pytest.mark.parametrize(
    "change",
    [{"isbn": "123"}, {"title": ""}, {"total_copies": -1}, {"total_copies": "muitas"}],
)
def test_invalid_book_is_422(client: TestClient, change: dict[str, Any]) -> None:
    assert client.post("/books", json={**BOOK, **change}).status_code == 422
    assert client.get("/books").json() == []
