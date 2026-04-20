"""
URL routing for staff app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

app_name = 'staff'

# Create router and register viewsets
router = DefaultRouter()
router.register(r'departments', views.DepartmentViewSet, basename='department')
router.register(r'staff', views.StaffProfileViewSet, basename='staff')
router.register(r'leaves', views.LeaveRequestViewSet, basename='leave_request')
router.register(r'attendance', views.AttendanceViewSet, basename='attendance')

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/stats/', views.DashboardStatisticsView.as_view(), name='dashboard_stats'),
]
