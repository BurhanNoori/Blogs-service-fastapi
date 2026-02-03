from main import app


def test_posts_route_registered():
    paths = {route.path for route in app.routes}
    assert "/posts/" in paths or "/posts" in paths
