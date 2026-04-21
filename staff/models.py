"""
Models for staff app.
"""

from django.db import models
from django.core.validators import MinValueValidator
from datetime import datetime


class Department(models.Model):
    """
    Model representing a department in the organization.
    """

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
        ]

    def __str__(self):
        """String representation of the department."""
        return self.name


class StaffProfile(models.Model):
    """
    Model representing a staff member's profile.
    """

    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='staff_profile'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='staff_members'
    )
    employee_id = models.CharField(max_length=20, unique=True, editable=False)
    designation = models.CharField(max_length=100)
    date_of_joining = models.DateField()
    salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    address = models.TextField(blank=True, null=True)
    emergency_contact = models.CharField(max_length=255, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Staff Profile'
        verbose_name_plural = 'Staff Profiles'
        ordering = ['employee_id']
        indexes = [
            models.Index(fields=['employee_id']),
        ]

    def __str__(self):
        """String representation of the staff profile."""
        return f"{self.employee_id} - {self.user.get_full_name()}"

    def save(self, *args, **kwargs):
        """
        Auto-generate employee_id if not set.
        """
        if not self.employee_id:
            last_staff = StaffProfile.objects.order_by('-id').first()
            if last_staff:
                # Extract number from last employee_id and increment
                last_number = int(last_staff.employee_id.replace('EMP', ''))
                new_number = last_number + 1
            else:
                new_number = 1

            self.employee_id = f'EMP{new_number:03d}'

        super().save(*args, **kwargs)


class LeaveRequest(models.Model):
    """
    Model representing a leave request.
    """

    LEAVE_TYPE_CHOICES = [
        ('SICK', 'Sick Leave'),
        ('CASUAL', 'Casual Leave'),
        ('EARNED', 'Earned Leave'),
        ('UNPAID', 'Unpaid Leave'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.CASCADE,
        related_name='leave_requests'
    )
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_leaves'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Leave Request'
        verbose_name_plural = 'Leave Requests'
        ordering = ['-created_at']

    def __str__(self):
        """String representation of the leave request."""
        return f"{self.staff.user.get_full_name()} - {self.leave_type} ({self.status})"

    @property
    def number_of_days(self):
        """
        Calculate the number of days for the leave request.
        """
        delta = self.end_date - self.start_date
        return delta.days + 1

    def approve(self, reviewed_by):
        """
        Approve the leave request.
        """
        self.status = 'APPROVED'
        self.reviewed_by = reviewed_by
        self.reviewed_at = datetime.now()
        self.save()

    def reject(self, reviewed_by):
        """
        Reject the leave request.
        """
        self.status = 'REJECTED'
        self.reviewed_by = reviewed_by
        self.reviewed_at = datetime.now()
        self.save()


class Attendance(models.Model):
    """
    Model representing daily attendance records.
    """

    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('HALF_DAY', 'Half Day'),
        ('ON_LEAVE', 'On Leave'),
    ]

    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    date = models.DateField()
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ABSENT'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Attendance'
        verbose_name_plural = 'Attendance Records'
        ordering = ['-date']
        unique_together = ['staff', 'date']
        indexes = [
            models.Index(fields=['staff', 'date']),
            models.Index(fields=['-date']),
        ]

    def __str__(self):
        """String representation of the attendance record."""
        return f"{self.staff.user.get_full_name()} - {self.date} ({self.status})"

    @property
    def duration(self):
        """
        Calculate the duration of work (check-out - check-in).
        """
        if self.check_in and self.check_out:
            from datetime import datetime as dt, timedelta
            # Convert time objects to datetime for calculation
            check_in = dt.combine(self.date, self.check_in)
            check_out = dt.combine(self.date, self.check_out)

            if check_out < check_in:
                # Handle case where check_out is on the next day
                check_out = dt.combine(
                    self.date + timedelta(days=1),
                    self.check_out
                )

            duration = check_out - check_in
            return duration
        return None
