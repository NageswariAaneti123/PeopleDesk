from decimal import Decimal, InvalidOperation
from uuid import uuid4
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .forms import EmployeeForm, AttendanceForm, LeaveRequestForm
from .models import Employee, Payment, Attendance, LeaveRequest

def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account has been created.")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request):
    today = timezone.localdate()

    # Employee statistics
    total_employees = Employee.objects.count()
    department_count = Employee.objects.values("department").distinct().count()
    salary_total = (
        Employee.objects.aggregate(total=Sum("salary"))["total"]
        or Decimal("0")
    )
    recent_employees = Employee.objects.all().order_by("-id")[:5]

    # Department chart
    department_data = list(
        Employee.objects.values("department")
        .annotate(total=Count("id"))
        .order_by("department")
    )

    # Monthly joining chart
    monthly_data = list(
        Employee.objects.annotate(month=TruncMonth("joining_date"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )

    chart_months = [
        item["month"].strftime("%b %Y")
        for item in monthly_data if item["month"]
    ]
    chart_counts = [
        item["total"]
        for item in monthly_data if item["month"]
    ]

    # Today's attendance
    today_attendance = Attendance.objects.filter(date=today)

    present_count = today_attendance.filter(status="PRESENT").count()
    absent_count = today_attendance.filter(status="ABSENT").count()
    half_day_count = today_attendance.filter(status="HALF_DAY").count()
    work_from_home_count = today_attendance.filter(
        status="WORK_FROM_HOME"
    ).count()

    recent_attendance = (
        Attendance.objects.select_related("employee")
        .filter(date=today)
        .order_by("-id")[:5]
    )

    # Leave statistics
    pending_leaves = LeaveRequest.objects.filter(status="PENDING").count()
    approved_leaves = LeaveRequest.objects.filter(status="APPROVED").count()
    rejected_leaves = LeaveRequest.objects.filter(status="REJECTED").count()

    recent_leaves = (
        LeaveRequest.objects.select_related("employee")
        .order_by("-created_at")[:5]
    )

    context = {
        "total_employees": total_employees,
        "department_count": department_count,
        "salary_total": salary_total,
        "recent_employees": recent_employees,
        "department_labels": [
            item["department"] for item in department_data
        ],
        "department_counts": [
            item["total"] for item in department_data
        ],
        "chart_months": chart_months,
        "chart_counts": chart_counts,

        # Attendance
        "present_count": present_count,
        "absent_count": absent_count,
        "half_day_count": half_day_count,
        "work_from_home_count": work_from_home_count,
        "recent_attendance": recent_attendance,

        # Leave
        "pending_leaves": pending_leaves,
        "approved_leaves": approved_leaves,
        "rejected_leaves": rejected_leaves,
        "recent_leaves": recent_leaves,
    }

    return render(request, "dashboard.html", context)

@login_required
def employee_list(request):
    employees = Employee.objects.all()
    search = request.GET.get("search", "").strip()
    department = request.GET.get("department", "").strip()
    if search:
        employees = employees.filter(name__icontains=search) | employees.filter(email__icontains=search)
    if department:
        employees = employees.filter(department__iexact=department)
    departments = Employee.objects.values_list("department", flat=True).distinct().order_by("department")
    return render(request, "employees/employee_list.html", {
        "employees": employees.distinct(), "search": search,
        "selected_department": department, "departments": departments,
    })

@login_required
def employee_create(request):
    form = EmployeeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Employee added successfully.")
        return redirect("employee_list")
    return render(request, "employees/employee_form.html", {"form": form, "page_title": "Add Employee"})

@login_required
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    form = EmployeeForm(request.POST or None, instance=employee)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Employee updated successfully.")
        return redirect("employee_list")
    return render(request, "employees/employee_form.html", {"form": form, "page_title": "Edit Employee"})

@login_required
def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        employee.delete()
        messages.success(request, "Employee deleted.")
        return redirect("employee_list")
    return render(request, "employees/employee_confirm_delete.html", {"employee": employee})

@login_required
def reports(request):
    departments = list(Employee.objects.values("department").annotate(total=Count("id")).order_by("department"))
    return render(request, "reports.html", {
        "department_labels": [x["department"] for x in departments],
        "department_counts": [x["total"] for x in departments],
    })

@login_required
def employee_export_csv(request):
    import csv
    from django.http import HttpResponse
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="peopledesk_employees.csv"'
    writer = csv.writer(response)
    writer.writerow(["Name", "Email", "Phone", "Department", "Designation", "Gender", "Salary", "Joining Date"])
    for e in Employee.objects.all():
        writer.writerow([e.name, e.email, e.phone, e.department, e.designation, e.gender, e.salary, e.joining_date])
    return response



@login_required
def payment_page(request):
    if request.method == "POST":
        raw_amount = request.POST.get("amount", "")
        payment_status = request.POST.get("status", "")

        try:
            amount = Decimal(raw_amount)
            if (
                not amount.is_finite()
                or amount <= 0
                or amount > Decimal("99999999.99")
            ):
                raise ValueError("Invalid amount")
            if payment_status not in {"SUCCESS", "FAILED"}:
                raise ValueError("Invalid payment status")
        except (InvalidOperation, ValueError, TypeError):
            messages.error(request, "Enter a valid amount and select a payment status.")
            return redirect("payments")

        transaction_id = f"PD{uuid4().hex[:14].upper()}"
        payment = Payment.objects.create(
            user=request.user,
            amount=amount,
            transaction_id=transaction_id,
            payment_method="Demo Payment",
            status=payment_status,
        )

        if payment.status == "SUCCESS":
            messages.success(
                request,
                f"Demo payment successful. Transaction ID: {payment.transaction_id}",
            )
        else:
            messages.error(
                request,
                f"Demo payment failed. Transaction ID: {payment.transaction_id}",
            )
        return redirect("payment_history")

    return render(request, "payments.html")


@login_required
def payment_history(request):
    payments = Payment.objects.filter(user=request.user)
    return render(request, "payment_history.html", {"payments": payments})


@login_required
def payment_reports(request):
    payments = Payment.objects.filter(user=request.user)
    total_payments = payments.count()
    successful_payments = payments.filter(status="SUCCESS").count()
    failed_payments = payments.filter(status="FAILED").count()
    total_amount = (
        payments.filter(status="SUCCESS").aggregate(total=Sum("amount"))["total"]
        or Decimal("0.00")
    )
    return render(request, "payment_reports.html", {
        "total_payments": total_payments,
        "successful_payments": successful_payments,
        "failed_payments": failed_payments,
        "total_amount": total_amount,
    })


@login_required
def employee_profile(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    attendance_records = employee.attendance_records.all()[:30]
    leave_requests = employee.leave_requests.all()[:20]
    return render(request, "employees/employee_profile.html", {"employee": employee, "attendance_records": attendance_records, "leave_requests": leave_requests})

@login_required
def attendance_list(request):
    records = Attendance.objects.select_related("employee").all()
    date_value = request.GET.get("date", "").strip()
    if date_value:
        records = records.filter(date=date_value)
    return render(request, "attendance/attendance_list.html", {"records": records, "selected_date": date_value})

@login_required
def attendance_create(request):
    form = AttendanceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        record = form.save(commit=False)
        Attendance.objects.update_or_create(employee=record.employee, date=record.date, defaults={"status": record.status, "check_in": record.check_in, "check_out": record.check_out, "remarks": record.remarks})
        messages.success(request, "Attendance saved successfully.")
        return redirect("attendance_list")
    return render(request, "attendance/attendance_form.html", {"form": form, "page_title": "Mark Attendance"})

@login_required
def leave_list(request):
    leaves = LeaveRequest.objects.select_related("employee", "reviewed_by").all()
    status = request.GET.get("status", "").strip()
    if status in {"PENDING", "APPROVED", "REJECTED"}:
        leaves = leaves.filter(status=status)
    return render(request, "leave/leave_list.html", {"leaves": leaves, "selected_status": status})

@login_required
def leave_create(request):
    form = LeaveRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Leave request submitted successfully.")
        return redirect("leave_list")
    return render(request, "leave/leave_form.html", {"form": form, "page_title": "Apply for Leave"})

@login_required
def leave_review(request, pk, decision):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    if request.method == "POST" and decision in {"approve", "reject"} and leave.status == "PENDING":
        leave.status = "APPROVED" if decision == "approve" else "REJECTED"
        leave.reviewed_by = request.user
        leave.reviewed_at = timezone.now()
        leave.save(update_fields=["status", "reviewed_by", "reviewed_at"])
        messages.success(request, f"Leave request {leave.status.lower()}.")
    return redirect("leave_list")
