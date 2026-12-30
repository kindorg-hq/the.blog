from clickers.models import Clicker

TUNNEL_IP = "10.0.0.7"


def like(client, post, ip):
    return client.post(f"/clickers/blocks/{post.slug}/like/", HTTP_CF_CONNECTING_IP=ip, HTTP_X_REAL_IP=TUNNEL_IP)


def test_each_visitor_behind_the_tunnel_has_one_vote(client, post):
    for ip in ("203.0.113.1", "203.0.113.2", "2001:db8::1", "203.0.113.1"):
        assert like(client, post, ip).status_code == 200
    assert Clicker.objects.count() == 3


def test_visitor_ip_is_not_stored(client, post):
    like(client, post, "203.0.113.1")
    stored = Clicker.objects.get().ipaddress
    assert stored.startswith("fd")
    assert "203.0.113.1" not in stored


def test_page_shows_own_vote_only(client, post):
    type(post).objects.update(text="[clicker like]")
    like(client, post, "203.0.113.1")
    url = f"/blog/{post.slug}/"
    assert b"status-voted" in client.get(url, HTTP_CF_CONNECTING_IP="203.0.113.1").content
    assert b"status-voted" not in client.get(url, HTTP_CF_CONNECTING_IP="203.0.113.2").content
