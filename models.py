from django.db import models
from django.utils import timezone
from datetime import date

class Employee(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    joining_date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.name} ({self.email})"


class Task(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    assigned_employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='tasks')

    def days_left(self):
        today = date.today()
        return (self.due_date - today).days

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.status == 'Pending':
            pending_count = Task.objects.filter(
                assigned_employee=self.assigned_employee,
                status='Pending'
            ).exclude(pk=self.pk).count()
            if pending_count >= 5:
                raise ValidationError(f"{self.assigned_employee.name} already has 5 pending tasks.")

    def __str__(self):
        return f"{self.title} ({self.status})"
