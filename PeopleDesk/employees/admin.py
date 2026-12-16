from django.contrib import admin
from .models import Employee, Payment

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "department", "designation", "salary", "joining_date")
    search_fields = ("name", "email", "department")
    list_filter = ("department", "gender")
    ordering = ("-created_at",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("transaction_id", "user", "amount", "payment_method", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("transaction_id", "user__username")
    ordering = ("-created_at",)

from .models import Attendance, LeaveRequest

admin.site.register(Attendance)
admin.site.register(LeaveRequest)
