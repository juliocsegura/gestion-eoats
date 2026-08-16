from django.contrib.auth.views import redirect_to_login

# Paths that stay reachable without an authenticated session.
EXEMPT_URL_PREFIXES = (
    '/admin/',
    '/accounts/login/',
    '/logout/',
    '/static/',
    '/media/',
)


class LoginRequiredMiddleware:
    """Gate the whole app behind login, mirroring the original combined project
    where every page lived behind the shared login screen."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated and not request.path.startswith(EXEMPT_URL_PREFIXES):
            return redirect_to_login(request.get_full_path())
        return self.get_response(request)
