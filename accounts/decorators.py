
from functools import wraps
from django.core.exceptions import PermissionDenied


def role_required(*allowed_roles):

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            user = request.user

            print("USERNAME:", user.username)
            print("GROUPS:", list(user.groups.values_list('name', flat=True)))
            print("ALLOWED ROLES:", allowed_roles)

            # Admin can access everything
            if user.is_superuser or user.groups.filter(name='Admin').exists():
                return view_func(request, *args, **kwargs)

            # Check allowed roles
            if user.groups.filter(name__in=allowed_roles).exists():
                return view_func(request, *args, **kwargs)

            raise PermissionDenied

        return wrapper

    return decorator
