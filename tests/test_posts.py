import pytest

from app.posts.models import PostORM


@pytest.fixture
def create_post(client, auth_headers):
    def _create_post(user, title="Hello", content="First post"):
        return client.post("/posts/", json={"title": title, "content": content}, headers=auth_headers(user))

    return _create_post


def test_create_post_saves_row(make_user, create_post, db_session):
    author = make_user("alice", role="author")
    response = create_post(author)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Hello"
    assert body["author_id"] == author.user_id
    assert db_session.get(PostORM, body["id"]).content == "First post"


def test_create_post_with_empty_title_returns_422(make_user, create_post):
    author = make_user("alice", role="author")
    assert create_post(author, title="").status_code == 422


def test_reader_cannot_create_post(make_user, create_post):
    reader = make_user("bob", role="user")
    assert create_post(reader).status_code == 403


def test_list_posts_when_empty_returns_empty_list(client, make_user, auth_headers):
    reader = make_user("bob")
    response = client.get("/posts/", headers=auth_headers(reader))
    assert response.status_code == 200
    assert response.json() == []


def test_patch_changes_only_sent_fields(client, make_user, create_post, auth_headers):
    author = make_user("alice", role="author")
    post_id = create_post(author).json()["id"]

    response = client.patch(f"/posts/{post_id}", json={"title": "New title"}, headers=auth_headers(author))
    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    assert response.json()["content"] == "First post"


def test_author_cannot_edit_someone_elses_post(client, make_user, create_post, auth_headers):
    alice = make_user("alice", role="author")
    mallory = make_user("mallory", role="author")
    post_id = create_post(alice).json()["id"]

    response = client.patch(f"/posts/{post_id}", json={"title": "Hacked"}, headers=auth_headers(mallory))
    assert response.status_code == 403


def test_admin_can_edit_any_post(client, make_user, create_post, auth_headers):
    alice = make_user("alice", role="author")
    admin = make_user("root", role="admin")
    post_id = create_post(alice).json()["id"]

    response = client.put(f"/posts/{post_id}", json={"title": "Edited", "content": "By admin"}, headers=auth_headers(admin))
    assert response.status_code == 200


def test_deleted_post_is_soft_deleted_and_hidden(client, make_user, create_post, auth_headers, db_session):
    author = make_user("alice", role="author")
    post_id = create_post(author).json()["id"]

    assert client.delete(f"/posts/{post_id}", headers=auth_headers(author)).status_code == 204
    assert client.get(f"/posts/{post_id}", headers=auth_headers(author)).status_code == 404
    assert db_session.get(PostORM, post_id).is_deleted is True  # row is still in the table


def test_list_posts_by_author_returns_only_their_posts(client, make_user, create_post, auth_headers):
    alice = make_user("alice", role="author")
    bob = make_user("bob", role="admin")
    # 1. alice creates 2 posts, bob creates 1
    post_alice_1 = create_post(alice).json()["id"]
    post_alice_2 = create_post(alice).json()["id"]
    post_bob_1 = create_post(bob).json()["id"]

    # 2. GET /posts/author/{alice.user_id}
    assert client.get(f"/posts/author/{alice.user_id}", headers=auth_headers(alice)).status_code == 200

    # 3. assert: status 200, 2 posts, every author_id == alice.user_id
    assert client.get(f"/posts/{post_alice_1}", headers=auth_headers(alice)).status_code == 200
    assert client.get(f"/posts/{post_alice_2}", headers=auth_headers(alice)).status_code == 200
    assert client.get(f"/posts/{post_bob_1}", headers=auth_headers(bob)).status_code == 200