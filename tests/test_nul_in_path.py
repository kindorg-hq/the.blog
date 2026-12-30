import pytest


@pytest.mark.parametrize("method, url", [
    ("get", "/blog/%00/"),
    ("get", "/subscribe/confirm/%00/"),
    ("get", "/unsubscribe/%00/"),
    ("post", "/clickers/blocks/%00/a/"),
    ("post", "/clickers/blocks/hello-world/%00/"),
])
def test_nul_in_path_is_404(client, post, method, url):
    assert getattr(client, method)(url).status_code == 404
