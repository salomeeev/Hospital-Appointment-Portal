from datetime import date, timedelta
# pyright: ignore [reportMissingImports]
from django.test import TestCase, Client
# pyrefly: ignore [missing-import]
from django.contrib.auth.models import User
# pyrefly: ignore [missing-import]
from django.urls import reverse
# pyrefly: ignore [missing-import]
from django.core.exceptions import ValidationError
# pyrefly: ignore [missing-import]
from django.db.utils import IntegrityError

from .models import Doctor, Patient, Appointment, MedicalReport
from .forms import AppointmentForm

class HospitalManagementTestCase(TestCase):
    def setUp(self):
        # 1. Create a Doctor (available Mondays and Wednesdays)
        self.doctor = Doctor.objects.create(
            name="Alice Smith",
            department="Cardiology",
            specialization="Heart Surgery",
            consultation_fee=150.00,
            available_days="Monday, Wednesday",
            active=True
        )

        # 2. Create Patient accounts
        self.user1 = User.objects.create_user(username="patient1", password="password123")
        self.patient1 = Patient.objects.create(
            user=self.user1,
            phone="1234567890",
            date_of_birth=date(1995, 5, 15),
            gender="Male",
            address="123 Health Ave"
        )
        
        self.user2 = User.objects.create_user(username="patient2", password="password123")
        self.patient2 = Patient.objects.create(
            user=self.user2,
            phone="9876543210",
            date_of_birth=date(1990, 8, 20),
            gender="Female",
            address="456 Wellness Rd"
        )

        # Setup Client
        self.client = Client()

    def test_doctor_days_parsing(self):
        """Test parsing of doctor available days string."""
        days_list = self.doctor.get_available_days_list
        self.assertEqual(days_list, ["Monday", "Wednesday"])

    def test_appointment_double_booking_database_constraint(self):
        """Test that duplicate doctor-date-slot appointments raise IntegrityError at DB level."""
        # Book a slot on a Monday (next Monday is safe to hardcode via delta)
        # We need a Monday. Let's find the next Monday.
        today = date.today()
        days_ahead = 0 - today.weekday()
        if days_ahead <= 0: # Target is Monday (weekday 0)
            days_ahead += 7
        next_monday = today + timedelta(days_ahead)

        # Create first appointment
        Appointment.objects.create(
            patient=self.patient1,
            patient_name="Patient One",
            phone="1234567890",
            doctor=self.doctor,
            appointment_date=next_monday,
            time_slot="10:00 AM",
            reason="Chest pain Checkup"
        )

        # Try to create duplicate appointment (same doctor, date, slot) for patient2
        with self.assertRaises(IntegrityError):
            Appointment.objects.create(
                patient=self.patient2,
                patient_name="Patient Two",
                phone="9876543210",
                doctor=self.doctor,
                appointment_date=next_monday,
                time_slot="10:00 AM",
                reason="Regular checkup"
            )

    def test_appointment_form_validators(self):
        """Test form validations for past date, wrong weekdays, and phone formats."""
        today = date.today()
        # Find next Tuesday (doctor works Mondays/Wednesdays)
        days_ahead = 1 - today.weekday()
        if days_ahead <= 0: # Target Tuesday (weekday 1)
            days_ahead += 7
        next_tuesday = today + timedelta(days_ahead)

        # Find next Monday (doctor works Mondays/Wednesdays)
        days_ahead_mon = 0 - today.weekday()
        if days_ahead_mon <= 0:
            days_ahead_mon += 7
        next_monday = today + timedelta(days_ahead_mon)

        # Case A: Date is in the past
        past_date = today - timedelta(days=2)
        form_past = AppointmentForm(data={
            'doctor': self.doctor.id,
            'appointment_date': past_date,
            'time_slot': '10:00 AM',
            'patient_name': 'Test',
            'phone': '1234567890',
            'reason': 'Checkup'
        })
        self.assertFalse(form_past.is_valid())
        self.assertIn('appointment_date', form_past.errors)

        # Case B: Date is on a Tuesday (Doctor is only Mon/Wed)
        form_wrong_day = AppointmentForm(data={
            'doctor': self.doctor.id,
            'appointment_date': next_tuesday,
            'time_slot': '10:00 AM',
            'patient_name': 'Test',
            'phone': '1234567890',
            'reason': 'Checkup'
        })
        self.assertFalse(form_wrong_day.is_valid())
        self.assertIn('appointment_date', form_wrong_day.errors)

        # Case C: Invalid phone format
        form_bad_phone = AppointmentForm(data={
            'doctor': self.doctor.id,
            'appointment_date': next_monday,
            'time_slot': '10:00 AM',
            'patient_name': 'Test',
            'phone': '12345abc', # alphabetic characters
            'reason': 'Checkup'
        })
        self.assertFalse(form_bad_phone.is_valid())
        self.assertIn('phone', form_bad_phone.errors)

        # Case D: Valid data
        form_valid = AppointmentForm(data={
            'doctor': self.doctor.id,
            'appointment_date': next_monday,
            'time_slot': '10:00 AM',
            'patient_name': 'Test Name',
            'phone': '1234567890',
            'reason': 'Checkup'
        })
        self.assertTrue(form_valid.is_valid())

    def test_ajax_get_slots_endpoint(self):
        """Test AJAX response for booked slot list."""
        today = date.today()
        days_ahead = 0 - today.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        next_monday = today + timedelta(days_ahead)

        # Book a slot first
        Appointment.objects.create(
            patient=self.patient1,
            patient_name="Patient One",
            phone="1234567890",
            doctor=self.doctor,
            appointment_date=next_monday,
            time_slot="09:00 AM",
            reason="Checkup"
        )

        response = self.client.get(reverse('get_booked_slots'), {
            'doctor_id': self.doctor.id,
            'date': next_monday.isoformat()
        })

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('booked_slots', data)
        self.assertIn('all_slots', data)
        self.assertEqual(data['booked_slots'], ["09:00 AM"])
        self.assertEqual(data['available_days'], "Monday, Wednesday")
