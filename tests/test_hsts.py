import os
import subprocess
import sys


def production_setting(name):
    code = f"from heynik_blog import settings; print(settings.{name})"
    env = {**os.environ, "DEBUG": "false", "SECRET_KEY": "test", "SENTRY_DSN": ""}
    return subprocess.check_output([sys.executable, "-c", code], env=env, text=True).strip()


def test_hsts_is_two_years_in_production():
    assert production_setting("SECURE_HSTS_SECONDS") == "63072000"


def test_hsts_header(client, db, settings):
    settings.SECURE_HSTS_SECONDS = 63072000
    assert client.get("/", secure=True)["Strict-Transport-Security"] == "max-age=63072000"
