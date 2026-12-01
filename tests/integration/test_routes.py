"""Integration tests: Flask routes and the REST API via the test client."""
import base64

import pytest

from framework.data_factory import DEFAULT_PASSWORD

pytestmark = pytest.mark.integration


def login(client, username, password=DEFAULT_PASSWORD):
    return client.post("/auth/login", data={"username": username,
                                            "password": password},
                       follow_redirects=True)


class TestAccessControl:
    @pytest.mark.parametrize("path", ["/", "/index", "/explore", "/edit_profile",
                                      "/messages", "/user/anyone"])
    def test_protected_pages_redirect_anonymous_users(self, client, path):
        resp = client.get(path)
        assert resp.status_code == 302
        assert "/auth/login" in resp.headers["Location"]
        assert "next=" in resp.headers["Location"]

    @pytest.mark.parametrize("path", ["/auth/login", "/auth/register",
                                      "/auth/reset_password_request"])
    def test_public_pages_load(self, client, path):
        assert client.get(path).status_code == 200

    def test_logged_in_user_is_redirected_away_from_login(self, client, make_user):
        user = make_user()
        login(client, user.username)
        resp = client.get("/auth/login")
        assert resp.status_code == 302

    def test_open_redirect_is_blocked(self, client, make_user):
        user = make_user()
        resp = client.post("/auth/login?next=https://evil.example.com/",
                           data={"username": user.username,
                                 "password": DEFAULT_PASSWORD})
        assert resp.headers["Location"] == "/index"


class TestFollowRoutes:
    def test_cannot_follow_yourself(self, client, make_user):
        user = make_user()
        login(client, user.username)
        resp = client.post(f"/follow/{user.username}", follow_redirects=True)
        assert b"You cannot follow yourself!" in resp.data

    def test_follow_unknown_user(self, client, make_user):
        login(client, make_user().username)
        resp = client.post("/follow/ghost", follow_redirects=True)
        assert b"User ghost not found." in resp.data

    def test_reset_link_with_invalid_token_goes_home(self, client):
        resp = client.get("/auth/reset_password/not-a-token")
        assert resp.status_code == 302


class TestErrorPages:
    def test_404_html_for_browsers(self, client, make_user):
        login(client, make_user().username)
        resp = client.get("/user/nobody-here", headers={"Accept": "text/html"})
        assert resp.status_code == 404
        assert b"Not Found" in resp.data

    def test_404_json_for_api_clients(self, client):
        resp = client.get("/no/such/page", headers={"Accept": "application/json"})
        assert resp.status_code == 404
        assert resp.get_json() == {"error": "Not Found"}


def basic_auth(username, password=DEFAULT_PASSWORD):
    raw = f"{username}:{password}".encode()
    return {"Authorization": "Basic " + base64.b64encode(raw).decode()}


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


class TestApi:
    def get_token(self, client, username, password=DEFAULT_PASSWORD):
        return client.post("/api/tokens", headers=basic_auth(username, password))

    def test_token_issued_for_valid_credentials(self, client, make_user):
        resp = self.get_token(client, make_user().username)
        assert resp.status_code == 200
        assert len(resp.get_json()["token"]) == 32

    def test_token_refused_for_wrong_password(self, client, make_user):
        resp = self.get_token(client, make_user().username, "wrong")
        assert resp.status_code == 401
        assert resp.get_json()["error"] == "Unauthorized"

    def test_api_requires_token(self, client, make_user):
        user = make_user()
        assert client.get(f"/api/users/{user.id}").status_code == 401
        assert client.get(f"/api/users/{user.id}",
                          headers=bearer("bad")).status_code == 401

    def test_get_user_with_token(self, client, make_user):
        user = make_user(username="apiuser")
        token = self.get_token(client, "apiuser").get_json()["token"]
        resp = client.get(f"/api/users/{user.id}", headers=bearer(token))
        assert resp.status_code == 200
        assert resp.get_json()["username"] == "apiuser"

    def test_revoked_token_stops_working(self, client, make_user):
        user = make_user()
        token = self.get_token(client, user.username).get_json()["token"]
        assert client.delete("/api/tokens", headers=bearer(token)).status_code == 204
        assert client.get(f"/api/users/{user.id}",
                          headers=bearer(token)).status_code == 401

    def test_create_user(self, client):
        resp = client.post("/api/users", json={"username": "viaapi",
                                               "email": "viaapi@example.com",
                                               "password": "pw"})
        assert resp.status_code == 201
        assert resp.headers["Location"].endswith(f"/api/users/{resp.get_json()['id']}")

    @pytest.mark.parametrize("missing", ["username", "email", "password"])
    def test_create_user_missing_field(self, client, missing):
        data = {"username": "x", "email": "x@example.com", "password": "pw"}
        del data[missing]
        resp = client.post("/api/users", json=data)
        assert resp.status_code == 400
        assert "must include" in resp.get_json()["message"]

    def test_create_user_duplicate_username(self, client, make_user):
        make_user(username="dupe")
        resp = client.post("/api/users", json={"username": "dupe",
                                               "email": "new@example.com",
                                               "password": "pw"})
        assert resp.status_code == 400

    def test_cannot_update_another_user(self, client, make_user):
        me, other = make_user(), make_user()
        token = self.get_token(client, me.username).get_json()["token"]
        resp = client.put(f"/api/users/{other.id}", json={"about_me": "hacked"},
                          headers=bearer(token))
        assert resp.status_code == 403

    def test_per_page_is_capped_at_100(self, client, make_user):
        user = make_user()
        token = self.get_token(client, user.username).get_json()["token"]
        resp = client.get("/api/users?per_page=1000", headers=bearer(token))
        assert resp.get_json()["_meta"]["per_page"] == 100
