"""
Serializers for staff app.
"""

from rest_framework import serializers
from django.db.models import Count, Q

from .models import Department, StaffProfile, LeaveRequest, Attendance


class DepartmentSerializer(serializers.ModelSerializer):
    """
    Serializer for Department model.
    """

    staff_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'description', 'staff_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

    def get_staff_count(self, obj):
        """
        Get the count of active staff in the department.
        """
        return StaffProfile.objects.filter(
            user__department=obj,
            is_active=True
        ).count()


class StaffProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for StaffProfile model.
    """

    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.SerializerMethodField(read_only=True)
    department_name = serializers.CharField(
        source='user.department.name',
        read_only=True
    )

    class Meta:
        model = StaffProfile
        fields = [
            'id',
            'employee_id',
            'user',
            'user_email',
            'user_name',
            'designation',
            'date_of_joining',
            'salary',
            'address',
            'emergency_contact',
            'is_active',
            'department_name',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'employee_id', 'created_at', 'updated_at']

    def get_user_name(self, obj):
        """
        Get the full name of the user.
        """
        return obj.user.get_full_name()


class StaffProfileCreateSerializer(serializers.Serializer):
    """
    Serializer for creating StaffProfile with nested User data.
    """

    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, min_length=8)
    designation = serializers.CharField(max_length=100)
    date_of_joining = serializers.DateField()
    salary = serializers.DecimalField(max_digits=12, decimal_places=2)
    address = serializers.CharField(required=False, allow_blank=True)
    emergency_contact = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True
    )
    role = serializers.ChoiceField(choices=['ADMIN', 'MANAGER', 'EMPLOYEE'])
    department = serializers.IntegerField(required=False)

    def create(self, validated_data):
        """
        Create a new user and staff profile.
        """
        from accounts.models import User

        # Extract user data
        email = validated_data.pop('email')
        first_name = validated_data.pop('first_name')
        last_name = validated_data.pop('last_name')
        phone = validated_data.pop('phone', '')
        password = validated_data.pop('password')
        role = validated_data.pop('role', 'EMPLOYEE')
        department_id = validated_data.pop('department', None)

        # Create user
        user = User.objects.create_user(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            password=password,
            role=role
        )

        # Set department if provided
        if department_id:
            user.department_id = department_id
            user.save()

        # Create staff profile
        staff_profile = StaffProfile.objects.create(
            user=user,
            **validated_data
        )

        return staff_profile


class LeaveRequestSerializer(serializers.ModelSerializer):
    """
    Serializer for LeaveRequest model.
    """

    staff_name = serializers.CharField(source='staff.user.get_full_name', read_only=True)
    staff_email = serializers.CharField(source='staff.user.email', read_only=True)
    reviewed_by_name = serializers.CharField(
        source='reviewed_by.get_full_name',
        read_only=True
    )
    number_of_days = serializers.IntegerField(read_only=True)

    class Meta:
        model = LeaveRequest
        fields = [
            'id',
            'staff',
            'staff_name',
            'staff_email',
            'leave_type',
            'start_date',
            'end_date',
            'number_of_days',
            'reason',
            'status',
            'reviewed_by',
            'reviewed_by_name',
            'reviewed_at',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'reviewed_by', 'reviewed_by_name', 'reviewed_at', 'created_at', 'updated_at']


class LeaveRequestApprovalSerializer(serializers.Serializer):
    """
    Serializer for leave request approval/rejection.
    """

    reason = serializers.CharField(required=False, allow_blank=True)

    def update(self, instance, validated_data):
        """
        Update the leave request status.
        """
        return instance


class AttendanceSerializer(serializers.ModelSerializer):
    """
    Serializer for Attendance model.
    """

    staff_name = serializers.CharField(source='staff.user.get_full_name', read_only=True)
    staff_email = serializers.CharField(source='staff.user.email', read_only=True)
    duration = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Attendance
        fields = [
            'id',
            'staff',
            'staff_name',
            'staff_email',
            'date',
            'check_in',
            'check_out',
            'status',
            'duration',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_duration(self, obj):
        """
        Get the duration of work.
        """
        duration = obj.duration
        if duration:
            hours, remainder = divmod(int(duration.total_seconds()), 3600)
            minutes = remainder // 60
            return f"{hours}h {minutes}m"
        return None


class AttendanceCheckInSerializer(serializers.Serializer):
    """
    Serializer for check-in action.
    """

    check_in = serializers.TimeField()


class DashboardStatisticsSerializer(serializers.Serializer):
    """
    Serializer for dashboard statistics.
    """

    total_staff = serializers.IntegerField()
    active_staff = serializers.IntegerField()
    inactive_staff = serializers.IntegerField()
    total_departments = serializers.IntegerField()
    pending_leaves = serializers.IntegerField()
    approved_leaves = serializers.IntegerField()
    rejected_leaves = serializers.IntegerField()
    today_present = serializers.IntegerField()
    today_absent = serializers.IntegerField()
    today_half_day = serializers.IntegerField()
    today_on_leave = serializers.IntegerField()
