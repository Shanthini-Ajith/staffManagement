"""
Views for staff app.
"""

from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Count, Q
from datetime import date

from .models import Department, StaffProfile, LeaveRequest, Attendance
from .serializers import (
    DepartmentSerializer,
    StaffProfileSerializer,
    StaffProfileCreateSerializer,
    LeaveRequestSerializer,
    LeaveRequestApprovalSerializer,
    AttendanceSerializer,
    AttendanceCheckInSerializer,
    DashboardStatisticsSerializer
)
from .filters import StaffProfileFilter, LeaveRequestFilter, AttendanceFilter
from accounts.permissions import IsAdmin, IsManagerOrAdmin


class DepartmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing departments.
    GET is allowed for authenticated users.
    POST, PUT, DELETE are allowed only for admins.
    """

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_permissions(self):
        """
        Override get_permissions to apply different permissions for different actions.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]


class StaffProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing staff profiles.
    """

    queryset = StaffProfile.objects.select_related('user', 'user__department').all()
    serializer_class = StaffProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = StaffProfileFilter
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'employee_id']
    ordering_fields = ['employee_id', 'date_of_joining', 'salary']
    ordering = ['employee_id']

    def get_serializer_class(self):
        """
        Use different serializer for create action.
        """
        if self.action == 'create':
            return StaffProfileCreateSerializer
        return StaffProfileSerializer

    def get_permissions(self):
        """
        Override get_permissions to apply different permissions for different actions.
        """
        if self.action in ['create', 'destroy']:
            permission_classes = [IsAdmin]
        elif self.action in ['update', 'partial_update']:
            permission_classes = [IsManagerOrAdmin | permissions.IsAuthenticated]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def attendance_summary(self, request, pk=None):
        """
        Get attendance summary for a staff member.
        """
        staff = self.get_object()
        today = timezone.now().date()

        # Get attendance records for the last 30 days
        from datetime import timedelta
        start_date = today - timedelta(days=30)

        attendance_records = Attendance.objects.filter(
            staff=staff,
            date__gte=start_date
        )

        summary = {
            'employee_id': staff.employee_id,
            'employee_name': staff.user.get_full_name(),
            'total_days': attendance_records.count(),
            'present': attendance_records.filter(status='PRESENT').count(),
            'absent': attendance_records.filter(status='ABSENT').count(),
            'half_day': attendance_records.filter(status='HALF_DAY').count(),
            'on_leave': attendance_records.filter(status='ON_LEAVE').count(),
            'period': f'{start_date} to {today}',
        }

        return Response(summary)

    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def leave_summary(self, request, pk=None):
        """
        Get leave summary for a staff member.
        """
        staff = self.get_object()

        leave_types = {
            'SICK': 0,
            'CASUAL': 0,
            'EARNED': 0,
            'UNPAID': 0,
        }

        # Get approved leaves
        for leave_type in leave_types.keys():
            count = LeaveRequest.objects.filter(
                staff=staff,
                leave_type=leave_type,
                status='APPROVED'
            ).count()
            leave_types[leave_type] = count

        pending_leaves = LeaveRequest.objects.filter(
            staff=staff,
            status='PENDING'
        ).count()

        summary = {
            'employee_id': staff.employee_id,
            'employee_name': staff.user.get_full_name(),
            'leaves_by_type': leave_types,
            'pending_leaves': pending_leaves,
        }

        return Response(summary)


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing leave requests.
    """

    queryset = LeaveRequest.objects.select_related('staff', 'staff__user', 'reviewed_by').all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = LeaveRequestFilter
    ordering_fields = ['created_at', 'start_date', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        """
        Filter leave requests based on user role.
        Employees see only their own leave requests.
        Managers see their department's leave requests.
        Admins see all leave requests.
        """
        user = self.request.user
        queryset = LeaveRequest.objects.select_related('staff', 'staff__user', 'reviewed_by')

        if user.is_admin():
            return queryset
        elif user.is_manager():
            # Get manager's department
            return queryset.filter(
                staff__user__department=user.department
            )
        else:
            # Employees see only their own
            return queryset.filter(staff__user=user)

    def get_permissions(self):
        """
        Override get_permissions to apply different permissions for different actions.
        """
        if self.action in ['create', 'list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsManagerOrAdmin | permissions.IsAuthenticated]
        elif self.action in ['approve', 'reject']:
            permission_classes = [IsManagerOrAdmin]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """
        Create a leave request for the current user.
        """
        user = self.request.user
        try:
            staff = StaffProfile.objects.get(user=user)
            serializer.save(staff=staff)
        except StaffProfile.DoesNotExist:
            return Response(
                {'detail': 'Staff profile not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAdmin])
    def approve(self, request, pk=None):
        """
        Approve a leave request.
        """
        leave_request = self.get_object()

        if leave_request.status != 'PENDING':
            return Response(
                {'detail': f'Cannot approve a {leave_request.status.lower()} leave request.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        leave_request.approve(request.user)

        serializer = self.get_serializer(leave_request)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAdmin])
    def reject(self, request, pk=None):
        """
        Reject a leave request.
        """
        leave_request = self.get_object()

        if leave_request.status != 'PENDING':
            return Response(
                {'detail': f'Cannot reject a {leave_request.status.lower()} leave request.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        leave_request.reject(request.user)

        serializer = self.get_serializer(leave_request)
        return Response(serializer.data)


class AttendanceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing attendance records.
    """

    queryset = Attendance.objects.select_related('staff', 'staff__user').all()
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = AttendanceFilter
    ordering_fields = ['date', 'created_at']
    ordering = ['-date']

    def get_permissions(self):
        """
        Override get_permissions to apply different permissions for different actions.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsManagerOrAdmin]
        elif self.action in ['check_in', 'check_out']:
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def check_in(self, request, pk=None):
        """
        Record check-in time for the current user.
        """
        attendance = self.get_object()
        user = request.user

        # Verify ownership
        if attendance.staff.user != user and not (user.is_manager() or user.is_admin()):
            return Response(
                {'detail': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = AttendanceCheckInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        attendance.check_in = serializer.validated_data['check_in']
        attendance.status = 'PRESENT'
        attendance.save()

        response_serializer = AttendanceSerializer(attendance)
        return Response(response_serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def check_out(self, request, pk=None):
        """
        Record check-out time for the current user.
        """
        attendance = self.get_object()
        user = request.user

        # Verify ownership
        if attendance.staff.user != user and not (user.is_manager() or user.is_admin()):
            return Response(
                {'detail': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = AttendanceCheckInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        attendance.check_out = serializer.validated_data['check_in']
        if attendance.status != 'HALF_DAY':
            attendance.status = 'PRESENT'
        attendance.save()

        response_serializer = AttendanceSerializer(attendance)
        return Response(response_serializer.data)


class DashboardStatisticsView(generics.GenericAPIView):
    """
    View for retrieving dashboard statistics.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = DashboardStatisticsSerializer

    def get(self, request, *args, **kwargs):
        """
        Get dashboard statistics.
        """
        today = date.today()

        # Calculate statistics
        total_staff = StaffProfile.objects.count()
        active_staff = StaffProfile.objects.filter(is_active=True).count()
        inactive_staff = StaffProfile.objects.filter(is_active=False).count()
        total_departments = Department.objects.count()

        pending_leaves = LeaveRequest.objects.filter(status='PENDING').count()
        approved_leaves = LeaveRequest.objects.filter(status='APPROVED').count()
        rejected_leaves = LeaveRequest.objects.filter(status='REJECTED').count()

        today_attendance = Attendance.objects.filter(date=today)
        today_present = today_attendance.filter(status='PRESENT').count()
        today_absent = today_attendance.filter(status='ABSENT').count()
        today_half_day = today_attendance.filter(status='HALF_DAY').count()
        today_on_leave = today_attendance.filter(status='ON_LEAVE').count()

        data = {
            'total_staff': total_staff,
            'active_staff': active_staff,
            'inactive_staff': inactive_staff,
            'total_departments': total_departments,
            'pending_leaves': pending_leaves,
            'approved_leaves': approved_leaves,
            'rejected_leaves': rejected_leaves,
            'today_present': today_present,
            'today_absent': today_absent,
            'today_half_day': today_half_day,
            'today_on_leave': today_on_leave,
        }

        serializer = self.get_serializer(data)
        return Response(serializer.data)
