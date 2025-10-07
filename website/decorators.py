from django.core.exceptions import PermissionDenied
from functools import wraps

def allowed_roles(roles=[]):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Check if user has any groups and one of them is allowed
            if request.user.groups.exists() and request.user.groups.filter(name__in=roles).exists():
                return view_func(request, *args, **kwargs)
            # Otherwise, raise PermissionDenied (403)
            raise PermissionDenied
        return wrapper
    return decorator

