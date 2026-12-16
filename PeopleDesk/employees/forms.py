from django import forms
from .models import Employee, Attendance, LeaveRequest

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ["name", "email", "phone", "department", "designation", "gender", "salary", "joining_date"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "name@example.com"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
            "designation": forms.TextInput(attrs={"class": "form-control"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "salary": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
            "joining_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ["employee", "date", "status", "check_in", "check_out", "remarks"]
        widgets = {"employee": forms.Select(attrs={"class":"form-select"}), "date": forms.DateInput(attrs={"class":"form-control", "type":"date"}), "status": forms.Select(attrs={"class":"form-select"}), "check_in": forms.TimeInput(attrs={"class":"form-control", "type":"time"}), "check_out": forms.TimeInput(attrs={"class":"form-control", "type":"time"}), "remarks": forms.TextInput(attrs={"class":"form-control"})}

class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ["employee", "leave_type", "start_date", "end_date", "reason"]
        widgets = {"employee": forms.Select(attrs={"class":"form-select"}), "leave_type": forms.Select(attrs={"class":"form-select"}), "start_date": forms.DateInput(attrs={"class":"form-control", "type":"date"}), "end_date": forms.DateInput(attrs={"class":"form-control", "type":"date"}), "reason": forms.Textarea(attrs={"class":"form-control", "rows":3})}
    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("start_date"), cleaned.get("end_date")
        if start and end and end < start:
            self.add_error("end_date", "End date must be on or after the start date.")
        return cleaned
