from django.db import models
from django.contrib.auth.models import User


class Doctor(models.Model):
    """Модель врача"""
    SPECIALTY_CHOICES = [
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
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    specialty = models.CharField(max_length=50, choices=SPECIALTY_CHOICES)
    phone = models.CharField(max_length=20)
    cabinet = models.CharField(max_length=10)
    experience_years = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Доктор {self.user.get_full_name()} - {self.get_specialty_display()}"
    
    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'


class Patient(models.Model):
    """Модель пациента"""
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    iin = models.CharField(max_length=12, unique=True, verbose_name='ИИН')
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.last_name} {self.first_name} (ИИН: {self.iin})"
    
    class Meta:
        verbose_name = 'Пациент'
        verbose_name_plural = 'Пациенты'


class Appointment(models.Model):
    """Модель приема"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    diagnosis = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Прием: {self.patient} - {self.doctor} ({self.appointment_date.strftime('%d.%m.%Y %H:%M')})"
    
    class Meta:
        verbose_name = 'Прием'
        verbose_name_plural = 'Приемы'
        ordering = ['-appointment_date']