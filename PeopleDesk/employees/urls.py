from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register_view, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/add/", views.employee_create, name="employee_create"),
    path("employees/<int:pk>/edit/", views.employee_update, name="employee_update"),
    path("employees/<int:pk>/", views.employee_profile, name="employee_profile"),
    path("attendance/", views.attendance_list, name="attendance_list"),
    path("attendance/add/", views.attendance_create, name="attendance_create"),
    path("leave/", views.leave_list, name="leave_list"),
    path("leave/apply/", views.leave_create, name="leave_create"),
    path("leave/<int:pk>/<str:decision>/", views.leave_review, name="leave_review"),
    path("employees/<int:pk>/delete/", views.employee_delete, name="employee_delete"),
    path("reports/", views.reports, name="reports"),
    path("employees/export/", views.employee_export_csv, name="employee_export_csv"),
    path("payments/", views.payment_page, name="payments"),
    path("payment-history/", views.payment_history, name="payment_history"),
    path("payment-reports/", views.payment_reports, name="payment_reports"),
]
