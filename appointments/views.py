from datetime import date
# pyrefly: ignore [missing-import]
from django.shortcuts import render, redirect, get_object_or_404
# pyrefly: ignore [missing-import]
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, View
# pyrefly: ignore [missing-import]
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
# pyrefly: ignore [missing-import]
from django.contrib.auth import login, logout
# pyrefly: ignore [missing-import]
from django.contrib import messages
# pyrefly: ignore [missing-import]
from django.http import JsonResponse
# pyrefly: ignore [missing-import]
from django.urls import reverse_lazy

from .models import Doctor, Patient, Appointment, MedicalReport
from .forms import PatientRegistrationForm, AppointmentForm, MedicalReportForm

# Department details mapping for Homepage showcase
DEPARTMENT_DETAILS = {
    'Cardiology': {
        'icon': 'fa-heart-pulse',
        'description': 'Heart checkups, ECG services, cardiovascular diagnosis, and advanced cardiac care.'
    },
    'Pediatrics': {
        'icon': 'fa-baby',
        'description': 'Child wellness, vaccinations, growth monitoring, and pediatric treatments.'
    },
    'Orthopedics': {
        'icon': 'fa-bone',
        'description': 'Bone, joint, muscle, spine, and sports injury care.'
    },
    'Neurology': {
        'icon': 'fa-brain',
        'description': 'Brain, nervous system, neurological disorders, and diagnostics.'
    },
    'Psychiatry': {
        'icon': 'fa-comments',
        'description': 'Mental health counseling, behavioral therapy, stress management, and psychiatric care.'
    },
    'Ophthalmology': {
        'icon': 'fa-eye',
        'description': 'Comprehensive eye examinations, vision correction, glaucoma, and retinal care.'
    },
    'Dermatology': {
        'icon': 'fa-shield-halved',
        'description': 'Skin, hair, nail treatments, cosmetic dermatology, and allergy management.'
    },
    'General Medicine': {
        'icon': 'fa-stethoscope',
        'description': 'Routine health checkups, preventive care, diagnosis, and treatment of common illnesses.'
    },
    'Gastroenterology': {
        'icon': 'fa-hand-holding-medical',
        'description': 'Digestive system diagnostics, stomach, liver, and bowel treatments.'
    },
    'ENT': {
        'icon': 'fa-ear-listen',
        'description': 'Ear, nose, throat diagnostics, hearing checkups, and treatments.'
    }
}

class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['doctors_count'] = Doctor.objects.filter(active=True).count()
        context['appointments_count'] = Appointment.objects.count()
        context['patients_count'] = Patient.objects.count()
        context['active_doctors'] = Doctor.objects.filter(active=True)[:4]
        
        # Query distinct departments from active doctors and build data list
        distinct_depts = (
            Doctor.objects.filter(active=True)
            .values_list('department', flat=True)
            .distinct()
            .order_by('department')
        )
        
        departments_data = []
        for dept in distinct_depts:
            details = DEPARTMENT_DETAILS.get(dept, {
                'icon': 'fa-house-chimney-medical',
                'description': 'Specialized healthcare consultations, diagnostics, and treatments by expert doctors.'
            })
            departments_data.append({
                'name': dept,
                'icon': details['icon'],
                'description': details['description']
            })
            
        context['departments'] = departments_data
        return context


class DoctorListView(ListView):
    model = Doctor
    template_name = 'doctor_list.html'
    context_object_name = 'doctors'

    def get_queryset(self):
        # We only display active doctors
        queryset = Doctor.objects.filter(active=True)
        search_query = self.request.GET.get('search', '')
        department_filter = self.request.GET.get('department', '')

        # Standard backend fallbacks, though JS does the real-time filter
        if search_query:
            queryset = queryset.filter(name__icontains=search_query) | queryset.filter(specialization__icontains=search_query)
        if department_filter:
            queryset = queryset.filter(department=department_filter)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Only show departments that have at least one active doctor
        context['departments'] = (
            Doctor.objects.filter(active=True)
            .values_list('department', flat=True)
            .distinct()
            .order_by('department')
        )
        return context


# ----------------- Authentication Views -----------------

class RegisterView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = PatientRegistrationForm()
        return render(request, 'accounts/register.html', {'form': form})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            patient = form.save()
            login(request, patient.user)
            messages.success(request, f"Welcome {patient.user.first_name}! Your profile was created successfully.")
            return redirect('dashboard')
        return render(request, 'accounts/register.html', {'form': form})


def logout_user(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('home')


# ----------------- Patient Dashboard & Appointment Views -----------------

class PatientDashboardView(LoginRequiredMixin, ListView):
    model = Appointment
    template_name = 'patient_dashboard.html'
    context_object_name = 'appointments'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_dashboard')
        if not hasattr(request.user, 'patient_profile'):
            messages.warning(request, "Please complete your patient registration first.")
            return redirect('register')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        # Return appointments of the current logged-in patient
        return Appointment.objects.filter(patient=self.request.user.patient_profile)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Separate into upcoming and past
        queryset = self.get_queryset()
        context['upcoming_appointments'] = queryset.filter(status__in=['Pending', 'Confirmed'])
        context['past_appointments'] = queryset.filter(status__in=['Completed', 'Cancelled'])
        return context


class AppointmentCreateView(LoginRequiredMixin, CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = 'appointment_form.html'
    success_url = reverse_lazy('dashboard')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.is_staff or request.user.is_superuser:
            messages.warning(request, "Staff accounts cannot book appointments. Redirected to Admin Portal.")
            return redirect('admin_dashboard')
        if not hasattr(request.user, 'patient_profile'):
            messages.error(request, "You must register as a patient to book an appointment.")
            return redirect('register')
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        initial = super().get_initial()
        doctor_id = self.request.GET.get('doctor_id')
        if doctor_id:
            doctor = get_object_or_404(Doctor, id=doctor_id, active=True)
            initial['doctor'] = doctor
        
        # Pre-fill patient details if profile exists
        patient = self.request.user.patient_profile
        initial['patient_name'] = self.request.user.get_full_name() or self.request.user.username
        initial['phone'] = patient.phone
        return initial

    def form_valid(self, form):
        form.instance.patient = self.request.user.patient_profile
        messages.success(self.request, "Your appointment request has been submitted successfully!")
        return super().form_valid(form)


class GetBookedSlotsView(View):
    def get(self, request, *args, **kwargs):
        doctor_id = request.GET.get('doctor_id')
        date_str = request.GET.get('date')
        
        if not doctor_id or not date_str:
            return JsonResponse({'error': 'Missing parameters'}, status=400)
        
        try:
            # Parse date
            appt_date = date.fromisoformat(date_str)
            doctor = Doctor.objects.get(id=doctor_id)
        except (ValueError, Doctor.DoesNotExist):
            return JsonResponse({'error': 'Invalid doctor ID or date format'}, status=400)

        # Get booked slots for the doctor on that date
        booked_appointments = Appointment.objects.filter(
            doctor=doctor, 
            appointment_date=appt_date
        ).exclude(status='Cancelled')
        
        booked_slots = [appt.time_slot for appt in booked_appointments]
        all_slots = [choice[0] for choice in Appointment.TIME_SLOT_CHOICES]

        return JsonResponse({
            'booked_slots': booked_slots,
            'all_slots': all_slots,
            'available_days': doctor.available_days
        })


# ----------------- Staff / Admin Dashboard & Operations -----------------

class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (self.request.user.is_staff or self.request.user.is_superuser)


class AdminDashboardView(StaffRequiredMixin, ListView):
    model = Appointment
    template_name = 'admin_dashboard.html'
    context_object_name = 'appointments'

    def get_queryset(self):
        queryset = Appointment.objects.all().select_related('doctor', 'patient__user')
        doctor_id = self.request.GET.get('doctor')
        status_filter = self.request.GET.get('status')

        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['doctors'] = Doctor.objects.filter(active=True)
        context['statuses'] = [choice[0] for choice in Appointment.STATUS_CHOICES]
        return context


class AppointmentStatusUpdateView(StaffRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        appointment = get_object_or_404(Appointment, pk=pk)
        action = request.POST.get('action')

        if action == 'confirm':
            appointment.status = 'Confirmed'
            messages.success(request, f"Appointment #{appointment.id} has been confirmed.")
        elif action == 'cancel':
            appointment.status = 'Cancelled'
            messages.warning(request, f"Appointment #{appointment.id} has been cancelled.")
        elif action == 'complete':
            appointment.status = 'Completed'
            messages.success(request, f"Appointment #{appointment.id} is marked as completed.")
        
        appointment.save()
        return redirect('admin_dashboard')


class MedicalReportCreateView(StaffRequiredMixin, CreateView):
    model = MedicalReport
    form_class = MedicalReportForm
    template_name = 'medical_report_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.appointment = get_object_or_404(Appointment, pk=self.kwargs.get('appointment_id'))
        # Prevent creating multiple reports for the same appointment
        if hasattr(self.appointment, 'medical_report'):
            messages.info(request, "Medical report already exists for this appointment.")
            return redirect('admin_dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['appointment'] = self.appointment
        return context

    def form_valid(self, form):
        form.instance.appointment = self.appointment
        # Set appointment status to Completed when generating the report
        self.appointment.status = 'Completed'
        self.appointment.save()
        messages.success(self.request, f"Medical report created successfully for {self.appointment.patient_name}.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('admin_dashboard')
