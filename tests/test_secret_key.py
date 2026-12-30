import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize("debug, key, starts", [
    ("false", "", False), ("false", "secret", True), ("true", "", True),
])
def test_secret_key_is_required_in_production(debug, key, starts):
    env = {**os.environ, "DEBUG": debug, "SECRET_KEY": key, "SENTRY_DSN": ""}
    result = subprocess.run([sys.executable, "-c", "import heynik_blog.settings"], env=env, capture_output=True, text=True)
    assert (result.returncode == 0) is starts
    assert starts or "SECRET_KEY is required" in result.stderr
