"""
Role-based access control decorators for WasteWise.
Groups: Admin | Operational Officer | Data Manager | Analyst
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def group_required(*group_names):
    """Redirect non-matching users to their dashboard."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            user_groups = set(request.user.groups.values_list('name', flat=True))
            if user_groups.intersection(set(group_names)):
                return view_func(request, *args, **kwargs)
            messages.error(request, "You don't have permission to access this resource.")
            return redirect('dashboard_redirect')
        return wrapper
    return decorator


def admin_or_manager_required(view_func):
    return group_required('Admin', 'Data Manager')(view_func)


def officer_required(view_func):
    return group_required('Admin', 'Operational Officer')(view_func)


def analyst_required(view_func):
    return group_required('Admin', 'Analyst', 'Data Manager', 'Operational Officer')(view_func)


def get_user_role(user):
    """Return primary role string for a user."""
    if user.is_superuser:
        return 'Admin'
    groups = list(user.groups.values_list('name', flat=True))
    priority = ['Admin', 'Data Manager', 'Operational Officer', 'Analyst']
    for role in priority:
        if role in groups:
            return role
    return 'Analyst'
