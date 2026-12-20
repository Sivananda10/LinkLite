import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
Base.metadata.create_all(bind=engine)


def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def register(email="test@example.com", password="safe-password"):
    response = client.post("/api/auth/register", json={"email": email, "password": password})
    assert response.status_code == 201
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_registration_login_and_protected_access():
    token = register()
    assert token
    response = client.get("/api/urls", headers=auth(token))
    assert response.status_code == 200

    duplicate = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "safe-password"},
    )
    assert duplicate.status_code == 409

    login = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "wrong-password"},
    )
    assert login.status_code == 401


def test_deployed_frontend_cors_preflight():
    origin = "https://linklite-frontend-newdeployment-siva-5edc.vercel.app"
    response = client.options(
        "/api/auth/register",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin


def test_cors_does_not_allow_unrelated_vercel_project():
    response = client.options(
        "/api/auth/register",
        headers={
            "Origin": "https://unrelated-project.vercel.app",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 400


def test_duplicate_policy_and_cross_user_access():
    token_a = register("a@example.com")
    token_b = register("b@example.com")
    payload = {"original_url": "https://example.com/article?q=one"}

    first = client.post("/api/shorten", json=payload, headers=auth(token_a))
    second = client.post("/api/shorten", json=payload, headers=auth(token_a))
    other = client.post("/api/shorten", json=payload, headers=auth(token_b))

    assert first.status_code in (200, 201)
    assert first.json()["short_code"] == second.json()["short_code"]
    assert first.json()["short_code"] != other.json()["short_code"]

    url_id = first.json()["id"]
    assert client.get(f"/api/urls/{url_id}", headers=auth(token_b)).status_code == 404
    assert client.delete(f"/api/urls/{url_id}", headers=auth(token_b)).status_code == 404


def test_redirect_click_and_delete():
    token = register("redirect@example.com")
    created = client.post(
        "/api/shorten",
        json={"original_url": "https://example.org/path"},
        headers=auth(token),
    )
    code = created.json()["short_code"]

    redirect = client.get(f"/{code}", follow_redirects=False)
    assert redirect.status_code == 302
    assert redirect.headers["location"] == "https://example.org/path"

    detail = client.get(f"/api/urls/{created.json()['id']}", headers=auth(token))
    assert detail.json()["click_count"] == 1

    deleted = client.delete(f"/api/urls/{created.json()['id']}", headers=auth(token))
    assert deleted.status_code == 204
    assert client.get(f"/{code}", follow_redirects=False).status_code == 404


def test_url_validation():
    token = register("validation@example.com")
    for destination in ("javascript:alert(1)", "ftp://example.com", "not a url"):
        response = client.post(
            "/api/shorten",
            json={"original_url": destination},
            headers=auth(token),
        )
        assert response.status_code == 422


def test_custom_alias_is_exact_and_conflicts_are_not_modified():
    token = register("custom@example.com")
    response = client.post(
        "/api/shorten",
        json={"original_url": "https://example.com/custom-target", "custom_alias": "My-Exact_Name"},
        headers=auth(token),
    )
    assert response.status_code == 200
    assert response.json()["short_code"] == "My-Exact_Name"
    assert response.json()["short_url"].endswith("/My-Exact_Name")
    redirect = client.get("/My-Exact_Name", follow_redirects=False)
    assert redirect.status_code == 302
    assert redirect.headers["location"] == "https://example.com/custom-target"

    conflict = client.post(
        "/api/shorten",
        json={"original_url": "https://another-example.com/", "custom_alias": "My-Exact_Name"},
        headers=auth(token),
    )
    assert conflict.status_code == 409
    assert conflict.json()["detail"] == "That exact custom link name is already in use"


def test_custom_alias_rejects_names_that_cannot_be_used_verbatim():
    token = register("custom-validation@example.com")
    response = client.post(
        "/api/shorten",
        json={"original_url": "https://example.com/", "custom_alias": "name with spaces"},
        headers=auth(token),
    )
    assert response.status_code == 422


def test_link_type_filtering_and_same_destination_can_have_both_types():
    token = register("types@example.com")
    destination = "https://example.com/products"

    generated = client.post(
        "/api/shorten",
        json={"original_url": destination},
        headers=auth(token),
    )
    custom = client.post(
        "/api/shorten",
        json={"original_url": destination, "custom_alias": "my-products"},
        headers=auth(token),
    )

    assert generated.status_code == 200
    assert custom.status_code == 200
    assert generated.json()["is_custom"] is False
    assert custom.json()["is_custom"] is True
    assert generated.json()["short_code"] != custom.json()["short_code"]

    custom_redirect = client.get(
        f"/{custom.json()['short_code']}", follow_redirects=False
    )
    assert custom_redirect.status_code == 302
    assert custom_redirect.headers["location"] == destination

    generated_links = client.get(
        "/api/urls?link_type=generated", headers=auth(token)
    ).json()
    custom_links = client.get(
        "/api/urls?link_type=custom", headers=auth(token)
    ).json()
    all_links = client.get("/api/urls", headers=auth(token)).json()

    assert generated_links["total"] == 1
    assert [link["id"] for link in generated_links["items"]] == [generated.json()["id"]]
    assert generated_links["total_clicks"] == 0
    assert custom_links["total"] == 1
    assert [link["id"] for link in custom_links["items"]] == [custom.json()["id"]]
    assert custom_links["total_clicks"] == 1
    assert all_links["total"] == 2
    assert all_links["total_clicks"] == 1

    other_user = register("other-types@example.com")
    assert client.get(
        "/api/urls?link_type=custom", headers=auth(other_user)
    ).json()["total"] == 0

    for link in (generated.json(), custom.json()):
        redirect = client.get(f"/{link['short_code']}", follow_redirects=False)
        assert redirect.status_code == 302
        assert redirect.headers["location"] == destination
