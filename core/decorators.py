from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied

def admin_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.is_superuser,
        login_url='login',
        redirect_field_name=None
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def staff_required(function=None):
    def is_staff(u):
        return u.is_active and (u.is_superuser or hasattr(u, 'staff'))
    
    actual_decorator = user_passes_test(
        is_staff,
        login_url='login',
        redirect_field_name=None
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def student_required(function=None):
    def is_student(u):
        return u.is_active and hasattr(u, 'student')
    
    actual_decorator = user_passes_test(
        is_student,
        login_url='login',
        redirect_field_name=None
    )
    if function:
        return actual_decorator(function)
    return actual_decorator
