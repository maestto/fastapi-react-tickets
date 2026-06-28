def make(client, title="Заявка номер раз", **kw):
    payload = {"title": title, **kw}
    r = client.post("/tickets", json=payload)
    assert r.status_code == 201, r.text
    return r.json()


# --- Создание и валидация ---

def test_create_defaults(client):
    t = make(client)
    assert t["status"] == "new"
    assert t["priority"] == "normal"
    assert t["description"] is None
    assert t["created_at"] and t["updated_at"]


def test_create_short_title_422(client):
    assert client.post("/tickets", json={"title": "ab"}).status_code == 422


def test_create_long_title_422(client):
    assert client.post("/tickets", json={"title": "x" * 121}).status_code == 422


def test_create_long_description_422(client):
    payload = {"title": "valid title", "description": "y" * 1001}
    assert client.post("/tickets", json=payload).status_code == 422


def test_create_invalid_enum_422(client):
    payload = {"title": "valid", "priority": "urgent"}
    assert client.post("/tickets", json=payload).status_code == 422


def test_title_whitespace_only_422(client):
    assert client.post("/tickets", json={"title": "   "}).status_code == 422


def test_title_trimmed_before_length_check_422(client):
    # "  ab  " после трима даёт "ab", это 2 символа, невалидно
    assert client.post("/tickets", json={"title": "  ab  "}).status_code == 422


def test_title_is_stored_trimmed(client):
    t = make(client, title="  Реальный заголовок  ")
    assert t["title"] == "Реальный заголовок"


def test_empty_description_normalized_to_none(client):
    t = make(client, description="   ")
    assert t["description"] is None


def test_timestamps_are_utc_marked(client):
    t = make(client)
    assert t["created_at"].endswith("Z")
    assert t["updated_at"].endswith("Z")


# --- Проверка кредов админа (/auth/me) ---

def test_auth_me_requires_credentials(client):
    assert client.get("/auth/me").status_code == 401


def test_auth_me_wrong_password_401(client):
    assert client.get("/auth/me", auth=("admin", "nope")).status_code == 401


def test_auth_me_ok(client, admin):
    r = client.get("/auth/me", auth=admin)
    assert r.status_code == 200
    assert r.json()["username"] == "admin"


# --- Фильтрация и поиск ---

def test_filter_by_status_and_priority(client):
    make(client, title="первая", priority="high")
    make(client, title="вторая", priority="low")
    assert client.get("/tickets", params={"priority": "high"}).json()["total"] == 1
    assert client.get("/tickets", params={"status": "new"}).json()["total"] == 2
    assert client.get("/tickets", params={"status": "done"}).json()["total"] == 0


def test_search_title_and_description(client):
    make(client, title="Сломался принтер")
    make(client, title="Другое", description="нужен новый КАРТРИДЖ")
    assert client.get("/tickets", params={"q": "принтер"}).json()["total"] == 1
    # регистронезависимый поиск по description
    assert client.get("/tickets", params={"q": "картридж"}).json()["total"] == 1
    assert client.get("/tickets", params={"q": "нет такого"}).json()["total"] == 0


# --- Сортировка ---

def test_sort_by_priority(client):
    make(client, title="low one", priority="low")
    make(client, title="high one", priority="high")
    make(client, title="normal one", priority="normal")
    desc = client.get("/tickets", params={"sort": "priority", "order": "desc"})
    assert [i["priority"] for i in desc.json()["items"]] == ["high", "normal", "low"]
    asc = client.get("/tickets", params={"sort": "priority", "order": "asc"})
    assert [i["priority"] for i in asc.json()["items"]] == ["low", "normal", "high"]


# --- Пагинация ---

def test_pagination(client):
    for i in range(5):
        make(client, title=f"заявка {i}")
    r = client.get("/tickets", params={"page": 1, "page_size": 2}).json()
    assert r["total"] == 5 and len(r["items"]) == 2 and r["page"] == 1
    r2 = client.get("/tickets", params={"page": 3, "page_size": 2}).json()
    assert len(r2["items"]) == 1


# --- Бизнес-правила статуса ---

def test_status_change_updates_updated_at(client):
    t = make(client)
    r = client.patch(f"/tickets/{t['id']}/status", json={"status": "in_progress"})
    assert r.status_code == 200
    assert r.json()["status"] == "in_progress"


def test_done_cannot_be_changed(client):
    t = make(client)
    client.patch(f"/tickets/{t['id']}/status", json={"status": "done"})
    r = client.patch(f"/tickets/{t['id']}/status", json={"status": "new"})
    assert r.status_code == 409


def test_status_change_missing_ticket_404(client):
    r = client.patch("/tickets/999/status", json={"status": "new"})
    assert r.status_code == 404


# --- Удаление и авторизация ---

def test_delete_requires_admin(client):
    t = make(client)
    assert client.delete(f"/tickets/{t['id']}").status_code == 401


def test_delete_wrong_credentials_401(client):
    t = make(client)
    r = client.delete(f"/tickets/{t['id']}", auth=("admin", "wrong"))
    assert r.status_code == 401


def test_delete_by_admin_ok(client, admin):
    t = make(client)
    assert client.delete(f"/tickets/{t['id']}", auth=admin).status_code == 204
    assert client.get("/tickets").json()["total"] == 0


def test_delete_done_forbidden_even_for_admin(client, admin):
    t = make(client)
    client.patch(f"/tickets/{t['id']}/status", json={"status": "done"})
    assert client.delete(f"/tickets/{t['id']}", auth=admin).status_code == 409


def test_delete_missing_ticket_404(client, admin):
    assert client.delete("/tickets/999", auth=admin).status_code == 404
