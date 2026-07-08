from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('doctors/', views.DoctorListView.as_view(), name='doctor_list'),
    
    # Authentication
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', views.logout_user, name='logout'),
    
    # Dashboards & Booking
    path('dashboard/', views.PatientDashboardView.as_view(), name='dashboard'),
    path('book/', views.AppointmentCreateView.as_view(), name='book_appointment'),
    path('get-slots/', views.GetBookedSlotsView.as_view(), name='get_booked_slots'),
    
    # Admin / Staff Dashboard
    path('admin-portal/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    path('admin-portal/update-status/<int:pk>/', views.AppointmentStatusUpdateView.as_view(), name='update_appointment_status'),
    path('admin-portal/create-report/<int:appointment_id>/', views.MedicalReportCreateView.as_view(), name='create_medical_report'),
]
