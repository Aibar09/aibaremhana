from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker
import random
from datetime import datetime, timedelta
from appointments.models import Doctor, Patient, Appointment


class Command(BaseCommand):
    help = 'Генерирует тестовые данные: врачей, пациентов и приемы'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=1000,
            help='Количество записей для генерации'
        )
    
    def handle(self, *args, **options):
        count = options['count']
        fake = Faker('ru_RU')
        
        self.stdout.write(self.style.WARNING(f'Начинаем генерацию {count} записей...'))
        
        # Создаем врачей
        self.stdout.write('Создание врачей...')
        specialties = [
            ('therapist', 'Терапевт'),
            ('cardiologist', 'Кардиолог'),
            ('neurologist', 'Невропатолог'),
            ('pediatrician', 'Педиатр'),
            ('surgeon', 'Хирург'),
            ('ophthalmologist', 'Офтальмолог'),
            ('dermatologist', 'Дерматолог'),
            ('dentist', 'Стоматолог'),
            ('gynecologist', 'Гинеколог'),
            ('urologist', 'Уролог'),
        ]
        
        doctors_created = 0
        for i in range(50):
            username = f'doctor_{i+1}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username,
                    password='password123',
                    first_name=fake.first_name(),
                    last_name=fake.last_name()
                )
                
                specialty, _ = random.choice(specialties)
                Doctor.objects.create(
                    user=user,
                    specialty=specialty,
                    phone=fake.phone_number()[:20],
                    cabinet=str(random.randint(1, 50)),
                    experience_years=random.randint(1, 30)
                )
                doctors_created += 1
        
        self.stdout.write(self.style.SUCCESS(f'Создано врачей: {doctors_created}'))
        
        # Создаем пациентов
        self.stdout.write('Создание пациентов...')
        patients_created = 0
        for i in range(count):
            iin = ''.join([str(random.randint(0, 9)) for _ in range(12)])
            
            if not Patient.objects.filter(iin=iin).exists():
                Patient.objects.create(
                    first_name=fake.first_name(),
                    last_name=fake.last_name(),
                    iin=iin,
                    date_of_birth=fake.date_of_birth(minimum_age=1, maximum_age=90),
                    phone=fake.phone_number()[:20],
                    address=fake.address()
                )
                patients_created += 1
                
                if patients_created % 100 == 0:
                    self.stdout.write(f'  Создано пациентов: {patients_created}')
        
        self.stdout.write(self.style.SUCCESS(f'Создано пациентов: {patients_created}'))
        
        # Создаем приемы
        self.stdout.write('Создание приемов...')
        doctors = list(Doctor.objects.all())
        patients = list(Patient.objects.all())
        
        if not doctors or not patients:
            self.stdout.write(self.style.ERROR('Нет врачей или пациентов!'))
            return
        
        statuses = ['pending', 'completed', 'cancelled']
        appointments_created = 0
        
        for i in range(count * 2):
            doctor = random.choice(doctors)
            patient = random.choice(patients)
            
            # Случайная дата в пределах последних 90 дней
            days_ago = random.randint(0, 90)
            hours = random.randint(8, 17)
            minutes = random.choice([0, 15, 30, 45])
            appointment_date = datetime.now() - timedelta(days=days_ago, hours=hours, minutes=minutes)
            
            status = random.choice(statuses)
            diagnosis = fake.sentence(nb_words=10) if status == 'completed' else ''
            notes = fake.text(max_nb_chars=100) if random.random() > 0.5 else ''
            
            Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                appointment_date=appointment_date,
                status=status,
                diagnosis=diagnosis,
                notes=notes
            )
            appointments_created += 1
            
            if appointments_created % 200 == 0:
                self.stdout.write(f'  Создано приемов: {appointments_created}')
        
        self.stdout.write(self.style.SUCCESS(f'Создано приемов: {appointments_created}'))
        
        self.stdout.write(self.style.SUCCESS('\nГенерация данных завершена!'))
        self.stdout.write(f'  Всего врачей: {Doctor.objects.count()}')
        self.stdout.write(f'  Всего пациентов: {Patient.objects.count()}')
        self.stdout.write(f'  Всего приемов: {Appointment.objects.count()}')