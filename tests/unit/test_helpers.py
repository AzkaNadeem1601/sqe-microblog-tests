"""Unit tests for helper modules: search, translate, locale, errors, messaging."""
import pytest

from app import get_locale
from app.api.errors import bad_request, error_response
from app.models import Message, Post
from app.search import add_to_index, query_index, remove_from_index
from app import translate as translate_module

pytestmark = pytest.mark.unit


class TestSearchWithoutElasticsearch:
    """Search is optional; with no Elasticsearch configured it must degrade safely."""

    def test_query_index_returns_empty(self, app):
        assert query_index("post", "anything", 1, 10) == ([], 0)

    def test_add_and_remove_are_no_ops(self, app, make_user, make_posts):
        post = make_posts(make_user(), 1)[0]
        assert add_to_index("post", post) is None
        assert remove_from_index("post", post) is None

    def test_post_search_returns_no_results(self, app):
        results, total = Post.search("hello", 1, 10)
        assert (list(results), total) == ([], 0)


class FakeResponse:
    def __init__(self, status_code, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class TestTranslate:
    def test_reports_missing_api_key(self, request_ctx):
        assert translate_module.translate("hola", "es", "en") == \
            "Error: the translation service is not configured."

    def test_returns_translated_text(self, app, request_ctx, monkeypatch):
        app.config["MS_TRANSLATOR_KEY"] = "fake-key"
        calls = {}

        def fake_post(url, headers, json):
            calls.update(url=url, headers=headers, json=json)
            return FakeResponse(200, [{"translations": [{"text": "hello"}]}])

        monkeypatch.setattr(translate_module.requests, "post", fake_post)
        assert translate_module.translate("hola", "es", "en") == "hello"
        assert "from=es&to=en" in calls["url"]
        assert calls["headers"]["Ocp-Apim-Subscription-Key"] == "fake-key"
        assert calls["json"] == [{"Text": "hola"}]

    @pytest.mark.parametrize("status", [400, 401, 500, 503])
    def test_reports_service_failure(self, app, request_ctx, monkeypatch, status):
        app.config["MS_TRANSLATOR_KEY"] = "fake-key"
        monkeypatch.setattr(translate_module.requests, "post",
                            lambda *a, **k: FakeResponse(status))
        assert translate_module.translate("hola", "es", "en") == \
            "Error: the translation service failed."


class TestLocaleSelection:
    @pytest.mark.parametrize("header,expected", [
        ("en-US,en;q=0.9", "en"),
        ("es-ES,es;q=0.9", "es"),
        ("es;q=0.4,en;q=0.8", "en"),   # quality values decide
        ("fr-FR,fr;q=0.9", None),      # unsupported language
        ("", None),
    ])
    def test_best_match(self, app, header, expected):
        with app.test_request_context(headers={"Accept-Language": header}):
            assert get_locale() == expected


class TestApiErrorResponse:
    def test_known_status_code(self):
        assert error_response(404) == ({"error": "Not Found"}, 404)

    def test_message_is_included(self):
        payload, status = error_response(403, "nope")
        assert payload == {"error": "Forbidden", "message": "nope"}
        assert status == 403

    def test_unknown_status_code(self):
        assert error_response(799) == ({"error": "Unknown error"}, 799)

    def test_bad_request_helper(self):
        assert bad_request("oops") == ({"error": "Bad Request", "message": "oops"}, 400)


class TestMessagesAndNotifications:
    def test_unread_count_counts_only_new_messages(self, db, make_user):
        alice, bob = make_user(), make_user()
        assert bob.unread_message_count() == 0
        db.session.add_all([Message(author=alice, recipient=bob, body="hi"),
                            Message(author=alice, recipient=bob, body="there")])
        db.session.commit()
        assert bob.unread_message_count() == 2
        assert alice.unread_message_count() == 0

    def test_add_notification_replaces_previous_one(self, db, make_user):
        user = make_user()
        user.add_notification("unread_message_count", 1)
        user.add_notification("unread_message_count", 5)
        db.session.commit()
        notes = db.session.scalars(user.notifications.select()).all()
        assert len(notes) == 1
        assert notes[0].get_data() == 5

    def test_notification_payload_round_trips_json(self, db, make_user):
        user = make_user()
        note = user.add_notification("task_progress",
                                     {"task_id": "abc", "progress": 50})
        db.session.commit()
        assert note.get_data() == {"task_id": "abc", "progress": 50}
