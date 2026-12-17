"""Health checks answer before the host check and the https redirect (6.1).

The container's own health check calls http://127.0.0.1:8000/api/health/.
With DEBUG=False that host is not allowed and plain http is redirected, so
the check failed and the site never started. Only these two read-only paths
skip those checks; they return no private data.
"""

from . import views

HEALTH_PATHS = {"/api/health/": views.health, "/api/ready/": views.ready}


class HealthCheckMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        view = HEALTH_PATHS.get(request.path_info)
        if view is not None and request.method in ("GET", "HEAD"):
            return view(request)
        return self.get_response(request)
