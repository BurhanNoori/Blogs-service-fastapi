from app.main import app


def test_posts_route_registered():
    paths = app.openapi()["paths"]
    assert "/posts/" in paths
