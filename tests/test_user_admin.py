from django.contrib import admin

from users.models import User


def test_ban_date_is_optional_in_admin(rf, user):
    request = rf.get("/")
    user.is_staff = user.is_superuser = True
    request.user = user
    form = admin.site._registry[User].get_form(request)
    optional = {"city", "country", "is_banned", "deleted_at"}
    assert not [name for name in optional if form.base_fields[name].required]
