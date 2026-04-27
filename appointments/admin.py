from django.contrib import admin
from .models import Doctor, Patient, Appointment


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialty', 'phone', 'cabinet', 'experience_years']
    list_filter = ['specialty']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'iin', 'date_of_birth', 'phone']
    list_filter = ['date_of_birth']
    search_fields = ['iin', 'first_name', 'last_name']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'appointment_date', 'status']
    list_filter = ['status', 'appointment_date']
    search_fields = ['patient__iin', 'patient__last_name', 'doctor__user__last_name']
    date_hierarchy = 'appointment_date'