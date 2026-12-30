import hashlib

import pytest

from inside.models import Subscriber

pytestmark = pytest.mark.django_db


def test_subscribe_confirm_unsubscribe(client, mailoutbox):
    assert client.post("/subscribe/", {"email": "reader@example.com"}).status_code == 200
    subscriber = Subscriber.objects.get()
    assert not subscriber.is_confirmed
    assert f"/subscribe/confirm/{subscriber.secret_hash}/" in mailoutbox[0].body

    client.get(f"/subscribe/confirm/{subscriber.secret_hash}/")
    subscriber.refresh_from_db()
    assert subscriber.is_confirmed

    client.get(f"/unsubscribe/{subscriber.secret_hash}/")
    assert not Subscriber.objects.exists()


def test_secret_is_not_derived_from_email(client, mailoutbox):
    client.post("/subscribe/", {"email": "reader@example.com"})
    secret = Subscriber.objects.get().secret_hash
    assert secret != hashlib.sha224(b"reader@example.com").hexdigest()
    assert Subscriber.generate_secret() != Subscriber.generate_secret()


@pytest.mark.parametrize("email", [
    "", "nope", "a" * 300 + "@example.com", "a@example.com\nBcc: b@example.com",
])
def test_bad_email_is_rejected(client, mailoutbox, email):
    response = client.post("/subscribe/", {"email": email})
    assert response.status_code == 200
    assert b"not an e-mail" in response.content
    assert not Subscriber.objects.exists()
    assert not mailoutbox
