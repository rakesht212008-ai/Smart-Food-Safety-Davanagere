from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

OFFICER = 'Food Officer'
INSPECTOR = 'Inspector'


def is_officer(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name=OFFICER).exists())


def is_inspector(user):
    return user.is_authenticated and user.groups.filter(name=INSPECTOR).exists()


def is_official(user):
    return is_officer(user) or is_inspector(user) or (user.is_authenticated and user.is_staff)


def require(test, login_url=None):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not test(request.user):
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return login_required(wrapper, login_url=login_url)
    return decorator


officer_required = require(is_officer, '/officer/login/')
official_required = require(is_official)
