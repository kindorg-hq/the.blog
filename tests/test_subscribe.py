import hashlib

import pytest
from django.test import Client

from inside.models import Subscriber

pytestmark = pytest.mark.django_db


def test_subscribe_confirm_unsubscribe(client, mailoutbox):
    assert client.post("/subscribe/", {"email": "reader@example.com"}).status_code == 200
    subscriber = Subscriber.objects.get()
    assert not subscriber.is_confirmed
    assert f"/subscribe/confirm/{subscriber.secret_hash}/" in mailoutbox[0].body

    client.post(f"/subscribe/confirm/{subscriber.secret_hash}/")
    subscriber.refresh_from_db()
    assert subscriber.is_confirmed

    client.post(f"/unsubscribe/{subscriber.secret_hash}/")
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


@pytest.mark.parametrize("path", ["/subscribe/confirm/{}/", "/unsubscribe/{}/"])
def test_opening_a_link_changes_nothing(client, path):
    subscriber = Subscriber.objects.create(email="reader@example.com", secret_hash="s3cret")
    response = client.get(path.format("s3cret"))
    assert response.status_code == 200
    assert b'<form method="post">' in response.content
    subscriber.refresh_from_db()
    assert not subscriber.is_confirmed


def test_mail_client_unsubscribes_in_one_click(client, mailoutbox):
    client.post("/subscribe/", {"email": "reader@example.com"})
    headers = mailoutbox[0].extra_headers
    secret = Subscriber.objects.get().secret_hash
    assert headers["List-Unsubscribe"] == f"<https://heynik.blog/unsubscribe/{secret}/>"
    assert headers["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click"

    mail_client = Client(enforce_csrf_checks=True)
    response = mail_client.post(f"/unsubscribe/{secret}/", {"List-Unsubscribe": "One-Click"})
    assert response.status_code == 200
    assert not Subscriber.objects.exists()


def test_confirm_with_unknown_secret_is_an_error(client):
    assert b"Unknown email" in client.post("/subscribe/confirm/nope/").content
