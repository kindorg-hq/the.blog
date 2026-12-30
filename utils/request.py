import hashlib
import hmac
from ipaddress import IPv6Address

from django.conf import settings


def parse_ip_address(request):
    ipaddress = request.META.get("HTTP_X_REAL_IP") \
        or request.META.get("HTTP_X_FORWARDED_FOR") \
        or request.META.get("REMOTE_ADDR") or ""

    if "," in ipaddress:  # multiple ips in the header
        ipaddress = ipaddress.split(",", 1)[0]
    return ipaddress


def visitor_hash(request):
    """Tells visitors apart without storing their IP.

    A keyed hash in the form of a private IPv6 address (fd..), because it is kept
    in Clicker.ipaddress. Behind the tunnel only Cloudflare's header has the
    visitor's IP: X-Real-IP is the tunnel's own.
    """
    ipaddress = request.META.get("HTTP_CF_CONNECTING_IP") or parse_ip_address(request)
    digest = hmac.new(settings.SECRET_KEY.encode(), ipaddress.encode(), hashlib.sha256).digest()
    return str(IPv6Address(b"\xfd" + digest[:15]))
