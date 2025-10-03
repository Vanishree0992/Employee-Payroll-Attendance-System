from django.urls import path
from . import views

app_name = "payroll"

urlpatterns = [
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/add/", views.employee_add, name="employee_add"),
    path("employees/<int:pk>/edit/", views.employee_edit, name="employee_edit"),
    path("employees/<int:pk>/delete/", views.employee_delete, name="employee_delete"),

    path("attendance/add/", views.attendance_create, name="attendance_create"),

    path("payroll/", views.payroll_dashboard, name="payroll_dashboard"),
    path("payroll/<int:emp_id>/<int:year>/<int:month>/pdf/", views.salary_pdf, name="salary_pdf"),
    path("payroll/<int:year>/<int:month>/excel/", views.export_payroll_excel, name="export_payroll_excel"),
]
