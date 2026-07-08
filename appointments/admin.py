from django.contrib import admin
from .models import Doctor, Patient, Appointment, MedicalReport

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'specialization', 'consultation_fee', 'available_days', 'active')
    list_filter = ('department', 'active')
    search_fields = ('name', 'specialization')


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'date_of_birth', 'gender')
    list_filter = ('gender',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'phone')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient_name', 'doctor', 'appointment_date', 'time_slot', 'status', 'created_at')
    list_filter = ('status', 'appointment_date', 'doctor')
    search_fields = ('patient_name', 'phone', 'doctor__name', 'reason')
    date_hierarchy = 'appointment_date'


@admin.register(MedicalReport)
class MedicalReportAdmin(admin.ModelAdmin):
    list_display = ('appointment', 'report_date')
    search_fields = ('appointment__patient_name', 'diagnosis')
