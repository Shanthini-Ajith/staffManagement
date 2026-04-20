"""
Custom filters for staff app.
"""

from django_filters import rest_framework as filters
from django.db.models import Q

from .models import StaffProfile, LeaveRequest, Attendance


class StaffProfileFilter(filters.FilterSet):
    """
    Filter for StaffProfile model.
    """

    department = filters.NumberFilter(
        field_name='user__department__id',
        label='Department'
    )
    is_active = filters.BooleanFilter(
        field_name='is_active',
        label='Is Active'
    )
    designation = filters.CharFilter(
        field_name='designation',
        lookup_expr='icontains',
        label='Designation'
    )

    class Meta:
        model = StaffProfile
        fields = ['department', 'is_active', 'designation']


class LeaveRequestFilter(filters.FilterSet):
    """
    Filter for LeaveRequest model.
    """

    status = filters.ChoiceFilter(
        field_name='status',
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
        ]
    )
    leave_type = filters.ChoiceFilter(
        field_name='leave_type',
        choices=[
            ('SICK', 'Sick Leave'),
            ('CASUAL', 'Casual Leave'),
            ('EARNED', 'Earned Leave'),
            ('UNPAID', 'Unpaid Leave'),
        ]
    )
    staff = filters.NumberFilter(
        field_name='staff__id',
        label='Staff'
    )
    date_from = filters.DateFilter(
        field_name='start_date',
        lookup_expr='gte',
        label='From Date'
    )
    date_to = filters.DateFilter(
        field_name='end_date',
        lookup_expr='lte',
        label='To Date'
    )

    class Meta:
        model = LeaveRequest
        fields = ['status', 'leave_type', 'staff', 'date_from', 'date_to']


class AttendanceFilter(filters.FilterSet):
    """
    Filter for Attendance model.
    """

    staff = filters.NumberFilter(
        field_name='staff__id',
        label='Staff'
    )
    date = filters.DateFilter(
        field_name='date',
        label='Date'
    )
    status = filters.ChoiceFilter(
        field_name='status',
        choices=[
            ('PRESENT', 'Present'),
            ('ABSENT', 'Absent'),
            ('HALF_DAY', 'Half Day'),
            ('ON_LEAVE', 'On Leave'),
        ]
    )

    class Meta:
        model = Attendance
        fields = ['staff', 'date', 'status']
