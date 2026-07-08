import os
import django
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital.settings')
django.setup()

# pyrefly: ignore [missing-import]
from django.contrib.auth import get_user_model
from appointments.models import Doctor, Patient, Appointment

User = get_user_model()

def seed():
    print("Starting database seeding process...")

    # 1. Create superuser (Admin)
    if not User.objects.filter(username='admin').exists():
        admin_user = User.objects.create_superuser('admin', 'admin@carepulse.com', 'admin123')
        admin_user.first_name = "CarePulse"
        admin_user.last_name = "Admin"
        admin_user.save()
        print("Superuser account created: (username: admin, password: admin123)")
    else:
        print("Admin user already exists. Skipping.")

    # 2. Create Doctors
    doctors_data = [
        {
            "name": "Sarah Jenkins",
            "department": "Cardiology",
            "specialization": "Interventional Cardiology & Valvular Heart Disease",
            "consultation_fee": 150.00,
            "available_days": "Monday, Wednesday, Friday",
            "active": True
        },
        {
            "name": "David Miller",
            "department": "Pediatrics",
            "specialization": "Pediatric Critical Care & Immunology",
            "consultation_fee": 110.00,
            "available_days": "Tuesday, Thursday",
            "active": True
        },
        {
            "name": "Robert Chen",
            "department": "Orthopedics",
            "specialization": "Spinal Surgery & Sports Medicine",
            "consultation_fee": 140.00,
            "available_days": "Wednesday, Friday",
            "active": True
        },
        {
            "name": "Elena Rostova",
            "department": "Neurology",
            "specialization": "Clinical Neurophysiology & Epilepsy Research",
            "consultation_fee": 180.00,
            "available_days": "Monday, Thursday",
            "active": True
        },
        {
            "name": "James Vance",
            "department": "General Medicine",
            "specialization": "Family Health & Preventive Medicine",
            "consultation_fee": 80.00,
            "available_days": "Monday, Tuesday, Wednesday, Thursday, Friday",
            "active": True
        },
        {
            "name": "Priya Sharma",
            "department": "Dermatology",
            "specialization": "Clinical Dermatology & Skin Oncology",
            "consultation_fee": 120.00,
            "available_days": "Tuesday, Thursday, Saturday",
            "active": True
        },
        {
            "name": "Marcus Webb",
            "department": "Ophthalmology",
            "specialization": "Retinal Surgery & Glaucoma Management",
            "consultation_fee": 160.00,
            "available_days": "Monday, Wednesday",
            "active": True
        },
        {
            "name": "Anika Patel",
            "department": "Psychiatry",
            "specialization": "Cognitive Behavioral Therapy & Mood Disorders",
            "consultation_fee": 200.00,
            "available_days": "Wednesday, Thursday, Friday",
            "active": True
        }
    ]

    doctors = []
    for doc in doctors_data:
        d, created = Doctor.objects.get_or_create(
            name=doc["name"],
            defaults={
                "department": doc["department"],
                "specialization": doc["specialization"],
                "consultation_fee": doc["consultation_fee"],
                "available_days": doc["available_days"],
                "active": doc["active"]
            }
        )
        if created:
            print(f"Doctor created: Dr. {d.name} ({d.department})")
        doctors.append(d)

    # 3. Create Sample Patient
    if not User.objects.filter(username='patient').exists():
        patient_user = User.objects.create_user('patient', 'patient@example.com', 'patient123')
        patient_user.first_name = "Salom"
        patient_user.last_name = "User"
        patient_user.save()

        patient_profile = Patient.objects.create(
            user=patient_user,
            phone="9876543210",
            date_of_birth=date(1996, 4, 12),
            gender="Male",
            address="78 Health Street, Sector 4, Metro City"
        )
        print("Sample patient account created: (username: patient, password: patient123)")
    else:
        patient_profile = Patient.objects.get(user__username='patient')
        print("Sample patient profile already exists. Skipping.")

    # 4. Create Sample Appointments
    # Find next Monday and Wednesday for appointments
    today = date.today()
    
    mon_days_ahead = 0 - today.weekday()
    if mon_days_ahead <= 0:
        mon_days_ahead += 7
    next_monday = today + timedelta(mon_days_ahead)

    wed_days_ahead = 2 - today.weekday()
    if wed_days_ahead <= 0:
        wed_days_ahead += 7
    next_wednesday = today + timedelta(wed_days_ahead)

    # Clean previous sample appointments to allow re-seeding
    Appointment.objects.filter(patient=patient_profile).delete()

    # Appointment 1 (Pending)
    Appointment.objects.create(
        patient=patient_profile,
        patient_name="Salom User",
        phone="9876543210",
        doctor=doctors[0],  # Dr. Sarah Jenkins (Cardiology, works Mon/Wed/Fri)
        appointment_date=next_monday,
        time_slot="10:00 AM",
        reason="Periodic cardiovascular checkup due to mild shortness of breath during workouts.",
        status="Pending"
    )

    # Appointment 2 (Confirmed)
    Appointment.objects.create(
        patient=patient_profile,
        patient_name="Salom User",
        phone="9876543210",
        doctor=doctors[2],  # Dr. Robert Chen (Orthopedics, works Wed/Fri)
        appointment_date=next_wednesday,
        time_slot="02:00 PM",
        reason="Follow up assessment for lower back pain radiating down the left leg.",
        status="Confirmed"
    )

    print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed()
