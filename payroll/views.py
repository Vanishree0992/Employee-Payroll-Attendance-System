from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import Count
from django.utils import timezone
import calendar

from .models import Employee, Attendance, SalarySlip
from .forms import EmployeeForm, AttendanceForm

# PDF & Excel
from reportlab.pdfgen import canvas
from io import BytesIO
import openpyxl


# -------------------
# Homepage
# -------------------
def home(request):
    """Landing page for the system"""
    return render(request, "home.html")


# -------------------
# Employee Views
# -------------------
def employee_list(request):
    q = request.GET.get("q", "")
    employees = Employee.objects.filter(is_active=True)
    if q:
        employees = employees.filter(first_name__icontains=q) | employees.filter(last_name__icontains=q)
    return render(request, "payroll/employee_list.html", {"employees": employees})


def employee_add(request):
    if request.method == "POST":
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee added successfully")
            return redirect("payroll:employee_list")
    else:
        form = EmployeeForm()
    return render(request, "payroll/employee_form.html", {"form": form, "title": "Add Employee"})


def employee_edit(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        form = EmployeeForm(request.POST, request.FILES, instance=emp)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee updated successfully")
            return redirect("payroll:employee_list")
    else:
        form = EmployeeForm(instance=emp)
    return render(request, "payroll/employee_form.html", {"form": form, "title": "Edit Employee"})


def employee_delete(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        emp.delete()
        messages.success(request, "Employee deleted successfully")
        return redirect("payroll:employee_list")
    return render(request, "payroll/employee_confirm_delete.html", {"employee": emp})


# -------------------
# Attendance Views
# -------------------
def attendance_create(request):
    if request.method == "POST":
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Attendance recorded")
            return redirect("payroll:employee_list")
    else:
        form = AttendanceForm()
    return render(request, "payroll/attendance_form.html", {"form": form})


# -------------------
# Payroll Dashboard
# -------------------
def payroll_dashboard(request):
    today = timezone.now().date()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))

    rows = []
    for emp in Employee.objects.filter(is_active=True):
        total_days = calendar.monthrange(year, month)[1]
        present_days = Attendance.objects.filter(
            employee=emp, date__year=year, date__month=month, status="present"
        ).count()
        basic = emp.salary
        allowances = 0
        deductions = (basic / total_days) * (total_days - present_days)
        net = basic + allowances - deductions
        rows.append({
            "employee": emp,
            "stats": {
                "present_days": present_days,
                "basic": basic,
                "allowances": allowances,
                "deductions": deductions,
                "net": net
            }
        })
    return render(request, "payroll/payroll_dashboard.html", {"rows": rows, "month": month, "year": year})


# -------------------
# Export Salary PDF
# -------------------
def salary_pdf(request, emp_id, year, month):
    emp = get_object_or_404(Employee, id=emp_id)
    buffer = BytesIO()
    p = canvas.Canvas(buffer)
    p.drawString(100, 800, f"Salary Slip: {emp.first_name} {emp.last_name}")
    p.drawString(100, 780, f"Month/Year: {month}/{year}")
    p.drawString(100, 760, f"Basic Salary: {emp.salary}")
    p.showPage()
    p.save()
    buffer.seek(0)
    return HttpResponse(buffer, content_type="application/pdf")


# -------------------
# Export Payroll Excel
# -------------------
def export_payroll_excel(request, year, month):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Payroll"
    ws.append(["Employee", "Basic", "Allowances", "Deductions", "Net Pay"])

    for emp in Employee.objects.filter(is_active=True):
        ws.append([f"{emp.first_name} {emp.last_name}", emp.salary, 0, 0, emp.salary])

    response = HttpResponse(
        content=openpyxl.writer.excel.save_virtual_workbook(wb),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="payroll_{month}_{year}.xlsx"'
    return response
