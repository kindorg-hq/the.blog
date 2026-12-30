from django.http import HttpResponseNotFound


def reject_nul_in_path(get_response):
    """Postgres cannot store or compare NUL, so any lookup by such a path is a 500."""
    def middleware(request):
        if "\0" in request.path:
            return HttpResponseNotFound()
        return get_response(request)
    return middleware
