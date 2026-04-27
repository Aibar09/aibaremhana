from django.shortcuts import render
from django.views.generic import ListView, DetailView
from django.core.paginator import Paginator
from django.db.models import Count, Q
from datetime import datetime, timedelta
import random
from .models import Doctor, Patient, Appointment


def dashboard(request):
    """Дашборд с статистикой и графиками"""
    
    # Основная статистика
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    
    # Статистика по статусам приемов
    status_counts = Appointment.objects.values('status').annotate(count=Count('id'))
    status_data = {'pending': 0, 'completed': 0, 'cancelled': 0}
    for item in status_counts:
        status_data[item['status']] = item['count']
    
    # Статистика по врачам (топ 10)
    doctor_stats = Doctor.objects.annotate(
        appointment_count=Count('appointments')
    ).order_by('-appointment_count')[:10]
    
    # Статистика по специальностям
    specialty_stats = Doctor.objects.values('specialty').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Приемы за последние 7 дней
    today = datetime.now().date()
    dates = []
    counts = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        count = Appointment.objects.filter(
            appointment_date__date=date
        ).count()
        dates.append(date.strftime('%d.%m'))
        counts.append(count)
    
    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'status_data': status_data,
        'doctor_stats': doctor_stats,
        'specialty_stats': specialty_stats,
        'dates': dates,
        'counts': counts,
    }
    
    return render(request, 'dashboard.html', context)


def patient_list(request):
    """Список пациентов с пагинацией и поиском"""
    patients = Patient.objects.all().order_by('-created_at')
    
    # Поиск по ИИН
    search_query = request.GET.get('search')
    if search_query:
        patients = patients.filter(iin__icontains=search_query)
    
    # Пагинация
    paginator = Paginator(patients, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'patients.html', {
        'page_obj': page_obj,
        'search_query': search_query or ''
    })


def doctor_list(request):
    """Список врачей"""
    doctors = Doctor.objects.all().order_by('specialty', 'user__last_name')
    return render(request, 'doctors.html', {'doctors': doctors})


def appointment_list(request):
    """Список приемов с пагинацией"""
    appointments = Appointment.objects.select_related(
        'patient', 'doctor'
    ).order_by('-appointment_date')
    
    # Фильтрация по статусу
    status_filter = request.GET.get('status')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    
    # Пагинация
    paginator = Paginator(appointments, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'appointments.html', {
        'page_obj': page_obj,
        'status_filter': status_filter
    })


def patient_detail(request, pk):
    """Детали пациента"""
    patient = Patient.objects.get(pk=pk)
    appointments = patient.appointments.all()[:10]
    return render(request, 'patient_detail.html', {
        'patient': patient,
        'appointments': appointments
    })


def doctor_detail(request, pk):
    """Детали врача"""
    doctor = Doctor.objects.get(pk=pk)
    appointments = doctor.appointments.all()[:10]
    return render(request, 'doctor_detail.html', {
        'doctor': doctor,
        'appointments': appointments
    })


def bi_dashboard(request):
    """BI дашборд с расширенной аналитикой"""
    
    # Статистика по месяцам
    monthly_stats = []
    month_names = ['Янв', 'Фев', 'Мар', 'Апр', 'Май', 'Июн', 'Июл', 'Авг', 'Сен', 'Окт', 'Ноя', 'Дек']
    for i in range(11, -1, -1):
        date = datetime.now() - timedelta(days=30*i)
        month_start = date.replace(day=1)
        if i == 0:
            month_end = datetime.now()
        else:
            next_month = date.replace(day=28) + timedelta(days=4)
            month_end = next_month.replace(day=1)
        
        count = Appointment.objects.filter(
            appointment_date__gte=month_start,
            appointment_date__lt=month_end
        ).count()
        monthly_stats.append({
            'month': month_names[month_start.month - 1],
            'count': count
        })
    
    # Распределение по возрастным группам
    today = datetime.now().date()
    age_groups = [0, 0, 0, 0, 0]  # 0-18, 19-35, 36-50, 51-65, 65+
    
    for patient in Patient.objects.all():
        age = (today - patient.date_of_birth).days // 365
        if age < 19:
            age_groups[0] += 1
        elif age < 36:
            age_groups[1] += 1
        elif age < 51:
            age_groups[2] += 1
        elif age < 66:
            age_groups[3] += 1
        else:
            age_groups[4] += 1
    
    # Статистика по специальностям
    specialty_data = {}
    specialty_names = {
        'therapist': 'Терапевт',
        'cardiologist': 'Кардиолог',
        'neurologist': 'Невропатолог',
        'pediatrician': 'Педиатр',
        'surgeon': 'Хирург',
        'ophthalmologist': 'Офтальмолог',
        'dermatologist': 'Дерматолог',
        'dentist': 'Стоматолог',
        'gynecologist': 'Гинеколог',
        'urologist': 'Уролог',
    }
    for doc in Doctor.objects.all():
        specialty = doc.specialty
        if specialty not in specialty_data:
            specialty_data[specialty] = 0
        specialty_data[specialty] += 1
    
    # Статистика по статусам
    status_counts = {'pending': 0, 'completed': 0, 'cancelled': 0}
    for appt in Appointment.objects.all():
        status_counts[appt.status] += 1
    
    # Топ врачей по приемам
    top_doctors = []
    for doctor in Doctor.objects.annotate(appt_count=Count('appointments')).order_by('-appt_count')[:10]:
        top_doctors.append({
            'name': doctor.user.get_full_name() or doctor.user.username,
            'specialty': specialty_names.get(doctor.specialty, doctor.specialty),
            'count': doctor.appt_count
        })
    
    # Статистика по дням недели
    weekday_stats = [0] * 7
    weekday_names = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
    for appt in Appointment.objects.all():
        weekday_stats[appt.appointment_date.weekday()] += 1
    
    # Среднее количество приемов в день
    total_appointments = Appointment.objects.count()
    avg_per_day = round(total_appointments / 90, 1) if total_appointments > 0 else 0
    
    context = {
        'monthly_stats': monthly_stats,
        'age_groups': age_groups,
        'specialty_data': specialty_data,
        'specialty_names': specialty_names,
        'status_counts': status_counts,
        'top_doctors': top_doctors,
        'weekday_stats': weekday_stats,
        'weekday_names': weekday_names,
        'total_patients': Patient.objects.count(),
        'total_doctors': Doctor.objects.count(),
        'total_appointments': total_appointments,
        'avg_per_day': avg_per_day,
    }
    
    return render(request, 'bi_dashboard.html', context)