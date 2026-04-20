"""
Admin configuration for staff app.
"""

from django.contrib import admin

from .models import Department, StaffProfile, LeaveRequest, Attendance


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """
    Admin interface for Department model.
    """

    list_display = ('name', 'created_at', 'updated_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {'fields': ('name', 'description')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    """
    Admin interface for StaffProfile model.
    """

    list_display = (
        'employee_id',
        'get_full_name',
        'designation',
        'date_of_joining',
        'is_active',
        'created_at'
    )
    list_filter = ('is_active', 'date_of_joining', 'created_at')
    search_fields = ('employee_id', 'user__email', 'user__first_name', 'user__last_name', 'designation')
    readonly_fields = ('employee_id', 'created_at', 'updated_at')
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Employment Details', {
            'fields': (
                'employee_id',
                'designation',
                'date_of_joining',
                'salary'
            )
        }),
        ('Personal Information', {
            'fields': (
                'address',
                'emergency_contact'
            )
        }),
        ('Status', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    def get_full_name(self, obj):
        """
        Get the full name of the staff member.
        """
        return obj.user.get_full_name()
    get_full_name.short_description = 'Name'


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    """
    Admin interface for LeaveRequest model.
    """

    list_display = (
        'get_employee_id',
        'get_full_name',
        'leave_type',
        'start_date',
        'end_date',
        'status',
        'created_at'
    )
    list_filter = ('status', 'leave_type', 'start_date', 'created_at')
    search_fields = (
        'staff__employee_id',
        'staff__user__email',
        'staff__user__first_name',
        'staff__user__last_name'
    )
    readonly_fields = ('created_at', 'updated_at', 'reviewed_at')
    fieldsets = (
        ('Staff Information', {'fields': ('staff',)}),
        ('Leave Details', {
            'fields': (
                'leave_type',
                'start_date',
                'end_date',
                'reason'
            )
        }),
        ('Status', {
            'fields': (
                'status',
                'reviewed_by',
                'reviewed_at'
            )
        }),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    def get_employee_id(self, obj):
        """
        Get the employee ID.
        """
        return obj.staff.employee_id
    get_employee_id.short_description = 'Employee ID'

    def get_full_name(self, obj):
        """
        Get the full name of the staff member.
        """
        return obj.staff.user.get_full_name()
    get_full_name.short_description = 'Name'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """
    Admin interface for Attendance model.
    """

    list_display = (
        'get_employee_id',
        'get_full_name',
        'date',
        'check_in',
        'check_out',
        'status',
        'created_at'
    )
    list_filter = ('status', 'date', 'created_at')
    search_fields = (
        'staff__employee_id',
        'staff__user__email',
        'staff__user__first_name',
        'staff__user__last_name'
    )
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Staff Information', {'fields': ('staff',)}),
        ('Attendance Details', {
            'fields': (
                'date',
                'check_in',
                'check_out',
                'status'
            )
        }),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    def get_employee_id(self, obj):
        """
        Get the employee ID.
        """
        return obj.staff.employee_id
    get_employee_id.short_description = 'Employee ID'

    def get_full_name(self, obj):
        """
        Get the full name of the staff member.
        """
        return obj.staff.user.get_full_name()
    get_full_name.short_description = 'Name'
