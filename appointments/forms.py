import re
from datetime import date
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Doctor, Patient, Appointment, MedicalReport

class PatientRegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}))
    first_name = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}))
    
    phone = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}))
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    gender = forms.ChoiceField(choices=Patient.GENDER_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    address = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Address'}))

    class Meta:
        model = Patient
        fields = ['phone', 'date_of_birth', 'gender', 'address']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError("This username is already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\+?1?\d{10,15}$', phone):
            raise ValidationError("Phone number must be numeric and between 10 to 15 digits.")
        return phone

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if dob >= date.today():
            raise ValidationError("Date of birth must be in the past.")
        return dob

    def save(self, commit=True):
        # First save the User model
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name']
        )
        # Then create and save the Patient profile
        patient = super().save(commit=False)
        patient.user = user
        if commit:
            patient.save()
        return patient


class AppointmentForm(forms.ModelForm):
    doctor = forms.ModelChoiceField(
        queryset=Doctor.objects.filter(active=True),
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_doctor'})
    )
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'id': 'id_appointment_date'})
    )
    time_slot = forms.ChoiceField(
        choices=Appointment.TIME_SLOT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_time_slot'})
    )
    patient_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Patient Full Name'})
    )
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contact Phone Number'})
    )
    reason = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Please specify the main symptoms or reason for visit'})
    )

    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'time_slot', 'patient_name', 'phone', 'reason']

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\+?1?\d{10,15}$', phone):
            raise ValidationError("Phone number must be numeric and between 10 to 15 digits.")
        return phone

    def clean_appointment_date(self):
        appt_date = self.cleaned_data.get('appointment_date')
        if appt_date < date.today():
            raise ValidationError("Appointment date cannot be in the past.")
        return appt_date

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        appt_date = cleaned_data.get('appointment_date')
        time_slot = cleaned_data.get('time_slot')

        if doctor and appt_date:
            # 1. Validate that the date weekday falls within the doctor's available weekdays
            day_of_week = appt_date.strftime('%A')  # e.g., "Monday"
            doctor_days = doctor.get_available_days_list  # e.g., ["Monday", "Wednesday"]
            
            # Check for case-insensitive match
            if not any(day_of_week.lower() == d.lower() for d in doctor_days):
                raise ValidationError({
                    'appointment_date': f"Dr. {doctor.name} is not available on {day_of_week}s. Working days: {doctor.available_days}."
                })

        if doctor and appt_date and time_slot:
            # 2. Check for double booking
            duplicate_exists = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appt_date,
                time_slot=time_slot
            ).exclude(pk=self.instance.pk if self.instance else None).exists()

            if duplicate_exists:
                raise ValidationError({
                    'time_slot': "This time slot is already booked for this doctor on the selected date."
                })

        return cleaned_data


class MedicalReportForm(forms.ModelForm):
    consultation_notes = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Consultation Summary / Patient History'})
    )
    diagnosis = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Diagnosis findings'})
    )
    prescription = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Medication names, dosage, duration, and instructions'})
    )

    class Meta:
        model = MedicalReport
        fields = ['consultation_notes', 'diagnosis', 'prescription']
