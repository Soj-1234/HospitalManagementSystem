from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, logout, login
from .models import Doctor
from .models import Patient
from .forms import DoctorForm,PatientForm
from .models import Appointment
from .forms import AppointmentForm
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.http import HttpResponse
from django.core.mail import send_mail
from .models import Doctor, Patient, Appointment
from django.db.models import Count
from django.utils.dateparse import parse_date
from django.contrib import messages

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings

import io
from django.utils.dateparse import parse_date


# About Page
def About(request):
    return render(request, 'about.html')

# Home / Index Page
def Index(request):
    if not request.user.is_staff:
        return redirect('login')
    return render(request, 'index.html')

# Contact Page
def Contact(request):
    return render(request, 'contact.html')

# Admin Login
def Login(request):
    error = ""
    if request.method == 'POST':
        u = request.POST['uname']
        p = request.POST['pwd']
        user = authenticate(username=u, password=p)
        if user is not None and user.is_staff:
            login(request, user)
            error = "no"
        else:
            error = "yes"
    return render(request, 'login.html', {'error': error})

# Admin Logout
def Logout_admin(request):
    if not request.user.is_staff:
        return redirect('login')
    logout(request)
    return redirect('login')

# Add Doctor
def add_doctor(request):
    if not request.user.is_staff:
        return redirect('login')
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('view_doctor')
    else:
        form = DoctorForm()
    return render(request, 'add_doctor.html', {'form': form})

# View Doctor
def view_doctor(request):
    if not request.user.is_staff:
        return redirect('login')
    doctors = Doctor.objects.all()
    return render(request, 'view_doctor.html', {'doctors': doctors})


def add_patient(request):
    if not request.user.is_staff:
        return redirect('login')
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('view_patient')
    else:
        form = PatientForm()
    return render(request, 'add_patient.html', {'form': form})

# View Patients
def view_patient(request):
    if not request.user.is_staff:
        return redirect('login')
    patients = Patient.objects.all()
    return render(request, 'view_patient.html', {'patients': patients})



def add_appointment(request):
    if not request.user.is_staff:
        return redirect('login')
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('view_appointment')
    else:
        form = AppointmentForm()
    return render(request, 'add_appointment.html', {'form': form})

def view_appointment(request):
    if not request.user.is_staff:
        return redirect('login')

    appointments = Appointment.objects.all().order_by('-date')
    filter_date = request.GET.get('date')

    if filter_date:
        try:
            date_obj = parse_date(filter_date)
            if date_obj:
                appointments = appointments.filter(date=date_obj)
        except:
            pass

    context = {
        'appointments': appointments,
        'filter_date': filter_date
    }
    return render(request, 'view_appointment.html', context)


# Edit Doctor
def edit_doctor(request, pid):
    if not request.user.is_staff:
        return redirect('login')
    doctor = Doctor.objects.get(id=pid)
    if request.method == "POST":
        form = DoctorForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            return redirect('view_doctor')
    else:
        form = DoctorForm(instance=doctor)
    return render(request, 'edit_doctor.html', {'form': form})

# Delete Doctor
def delete_doctor(request, pid):
    if not request.user.is_staff:
        return redirect('login')
    doctor = Doctor.objects.get(id=pid)
    doctor.delete()
    return redirect('view_doctor')


def edit_patient(request, pid):
    if not request.user.is_staff:
        return redirect('login')
    patient = Patient.objects.get(id=pid)
    if request.method == "POST":
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('view_patient')
    else:
        form = PatientForm(instance=patient)
    return render(request, 'edit_patient.html', {'form': form})

def delete_patient(request, pid):
    if not request.user.is_staff:
        return redirect('login')
    patient = Patient.objects.get(id=pid)
    patient.delete()
    return redirect('view_patient')





def dashboard(request):
    if not request.user.is_staff:
        return redirect('login')

    doctor_count = Doctor.objects.count()
    patient_count = Patient.objects.count()
    appointment_count = Appointment.objects.count()

    # Count appointments by status
    status_data = Appointment.objects.values('status').annotate(count=Count('id'))
    status_labels = [entry['status'] for entry in status_data]
    status_values = [entry['count'] for entry in status_data]

    context = {
        'doctor_count': doctor_count,
        'patient_count': patient_count,
        'appointment_count': appointment_count,
        'status_labels': status_labels,
        'status_values': status_values,
    }
    return render(request, 'dashboard.html', context)


def patient_invoice(request, pid=None):
    if not request.user.is_staff:
        return redirect('login')

    if pid is None:
        patients = Patient.objects.all()
        return render(request, 'select_patient_invoice.html', {'patients': patients})

    patient = get_object_or_404(Patient, id=pid)
    appointments = Appointment.objects.filter(patient=patient)

    context = {
        'patient': patient,
        'appointments': appointments
    }

    # For browser view
    if request.GET.get("format") != "pdf":
        return render(request, 'invoice.html', context)

    # For PDF download
    template = get_template('invoice.html')
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{patient.name}.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response


def confirm_appointment(request, id):
    appointment = get_object_or_404(Appointment, id=id)
    appointment.status = 'Confirmed'
    appointment.save()

    subject = 'Your Appointment Has Been Confirmed'
    recipient = appointment.patient.email

    html_content = render_to_string('invoice_email.html', {'appointment': appointment})

    email = EmailMessage(subject, html_content, settings.EMAIL_HOST_USER, [recipient])
    email.content_subtype = 'html'  # Send as HTML email

    try:
        email.send()
        messages.success(request, "Appointment confirmed and invoice sent to patient's email.")
    except Exception as e:
        messages.warning(request, f"Appointment confirmed, but email not sent. Error: {e}")

    return redirect('view_appointment')

def reject_appointment(request, id):
    appt = get_object_or_404(Appointment, id=id)
    appt.status = 'Rejected'
    appt.save()

    # Send rejection email
    subject = 'Appointment Rejected - LifeSync'
    message = f"Hello {appt.patient.name},\n\nWe regret to inform you that your appointment with Dr. {appt.doctor.name} on {appt.date} at {appt.time} has been rejected.\n\nPlease try booking another slot.\n\nRegards,\nLifeSync Hospital"
    recipient = appt.patient.email

    send_mail(subject, message, 'your_email@gmail.com', [recipient], fail_silently=False)

    return redirect('view_appointment')



def edit_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Appointment updated successfully.')
            return redirect('view_appointment')
    else:
        form = AppointmentForm(instance=appointment)

    return render(request, 'edit_appointment.html', {'form': form})

def delete_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.delete()
    messages.success(request, 'Appointment deleted successfully.')
    return redirect('view_appointment')



def appointment_invoice(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    appointments = Appointment.objects.filter(patient=patient)

    return render(request, 'invoice.html', {
        'patient': patient,
        'appointments': appointments
    })
