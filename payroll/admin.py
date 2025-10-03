from django.contrib import admin
from .models import Employee, Attendance, SalarySlip


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('first_name','last_name','email','department','position','salary','is_active')
    search_fields = ('first_name','last_name','email','department')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('employee','date','status','check_in','check_out')
    list_filter = ('status','date')


@admin.register(SalarySlip)
class SalarySlipAdmin(admin.ModelAdmin):
    list_display = ('employee','month','year','net_pay','created_at')
    ordering = ('-year','-month')