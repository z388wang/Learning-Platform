def test_root_is_public(anon_client):
    r = anon_client.get("/")
    assert r.status_code == 200
    assert r.json() == {"message": "It works"}


def test_health_is_public(anon_client):
    # CI's post-deploy smoke test hits this without a key, so it must stay open.
    r = anon_client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "healthy"}


def test_items_require_a_token(anon_client):
    assert anon_client.get("/items").status_code == 401
    assert anon_client.post("/items", json={"name": "x"}).status_code == 401
    assert anon_client.delete("/items/1").status_code == 401


def test_a_forged_token_is_rejected(anon_client):
    import jwt

    forged = jwt.encode({"sub": "1"}, "not-the-server-secret", algorithm="HS256")
    r = anon_client.get("/items", headers={"Authorization": f"Bearer {forged}"})
    assert r.status_code == 401


def test_list_is_empty_initially(client):
    r = client.get("/items")
    assert r.status_code == 200
    assert r.json() == []


def test_create_item(client):
    r = client.post("/items", json={"name": "widget", "description": "a thing"})
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == 1
    assert body["name"] == "widget"
    assert body["description"] == "a thing"


def test_description_is_optional(client):
    r = client.post("/items", json={"name": "bare"})
    assert r.status_code == 200
    assert r.json()["description"] is None


def test_create_then_list(client):
    client.post("/items", json={"name": "one"})
    client.post("/items", json={"name": "two"})
    r = client.get("/items")
    assert [i["name"] for i in r.json()] == ["one", "two"]


def test_get_one_item(client):
    created = client.post("/items", json={"name": "findme"}).json()
    r = client.get(f"/items/{created['id']}")
    assert r.status_code == 200
    assert r.json()["name"] == "findme"


def test_get_missing_item_is_404(client):
    r = client.get("/items/999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Item not found"


def test_delete_item(client):
    created = client.post("/items", json={"name": "doomed"}).json()
    r = client.delete(f"/items/{created['id']}")
    assert r.status_code == 200
    assert r.json() == {"deleted": created["id"]}
    assert client.get("/items") .json() == []


def test_delete_missing_item_is_404(client):
    r = client.delete("/items/999")
    assert r.status_code == 404


def test_name_is_required(client):
    r = client.post("/items", json={"description": "no name"})
    assert r.status_code == 422


def test_collection_route_has_no_trailing_slash(client):
    """Regression guard for the Lambda function URL behaviour.

    Function URLs strip a trailing slash, so a route whose canonical path ends
    in one can never be reached: FastAPI redirects to add the slash and the URL
    strips it again, looping until the client gives up. "/items" must therefore
    answer directly rather than redirect.
    """
    r = client.get("/items", follow_redirects=False)
    assert r.status_code == 200, "GET /items must not redirect"

    r = client.post("/items", json={"name": "x"}, follow_redirects=False)
    assert r.status_code == 200, "POST /items must not redirect"
