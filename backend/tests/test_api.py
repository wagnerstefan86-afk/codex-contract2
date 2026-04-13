from app.seeds import run_seed


def test_contracts_endpoint(client, db_session):
    run_seed(db_session)
    response = client.get("/api/contracts")
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_findings_endpoint(client, db_session):
    run_seed(db_session)
    response = client.get("/api/findings")
    assert response.status_code == 200
    body = response.json()
    assert body
    assert "title" in body[0]
    assert "topic" in body[0]


def test_document_not_found_returns_404(client):
    response = client.get("/api/documents/99999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Dokument nicht gefunden"


def test_upload_empty_file_returns_400(client):
    response = client.post(
        "/api/documents/upload",
        params={"contract_external_id": "C-EMPTY"},
        files={"file": ("leer.txt", b"", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Hochgeladene Datei ist leer"


def test_upload_duplicate_file_same_contract_returns_409(client):
    payload = {
        "params": {"contract_external_id": "C-DUP"},
        "files": {"file": ("vertrag.txt", b"audit\n\nincident", "text/plain")},
    }
    first = client.post("/api/documents/upload", **payload)
    assert first.status_code == 200

    second = client.post("/api/documents/upload", **payload)
    assert second.status_code == 409
    assert second.json()["detail"] == "Datei für diesen Vertrag bereits hochgeladen"
