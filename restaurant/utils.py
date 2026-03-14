from django.contrib.auth.decorators import user_passes_test
from restaurant.models import EmployeeProfile


def build_base_context(request):
    """Adds role & profile info to context for navbar."""
    ctx = {}
    if request.user.is_authenticated:
        try:
            profile = EmployeeProfile.objects.get(user=request.user)
            ctx["user_role"] = profile.role
        except EmployeeProfile.DoesNotExist:
            ctx["user_role"] = None
    return ctx


def role_required(roles):
    """Restrict view to specific employee roles."""
    def check_role(user):
        if user.is_superuser:
            return True
        try:
            profile = EmployeeProfile.objects.get(user=user)
            return profile.role in roles
        except EmployeeProfile.DoesNotExist:
            return False
    return user_passes_test(check_role)
