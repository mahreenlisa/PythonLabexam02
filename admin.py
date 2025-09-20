from django.contrib import admin
from django.utils.html import format_html
from .models import Employee, Task
from django.forms.models import BaseInlineFormSet
from django.core.exceptions import ValidationError
from datetime import date

# Inline tasks in Employee
class TaskInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        for form in self.forms:
            if not hasattr(form, 'cleaned_data'):
                continue
            data = form.cleaned_data
            if not data or data.get('DELETE', False):
                continue
            employee = data.get('assigned_employee')
            status = data.get('status')
            if status == 'Pending':
                pending_count = Task.objects.filter(
                    assigned_employee=employee,
                    status='Pending'
                ).exclude(pk=form.instance.pk).count()
                if pending_count >= 5:
                    raise ValidationError(f"{employee.name} already has 5 pending tasks.")

class TaskInline(admin.TabularInline):
    model = Task
    extra = 1
    formset = TaskInlineFormSet
    fields = ('title', 'description', 'due_date', 'status')

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'joining_date')
    search_fields = ('name', 'email', 'department')
    inlines = [TaskInline]

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'assigned_employee', 'status', 'days_left')
    search_fields = ('title',)
    list_filter = ('status',)

    def days_left(self, obj):
        remaining = obj.days_left()
        if remaining < 0:
            return format_html('<span style="color:red;">{}</span>', remaining)
        return remaining
    days_left.short_description = 'Days Left'
