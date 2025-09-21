"""
URL configuration for hospitalmanagement project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from hospital.views import *  # Already imports add_doctor, view_doctor, etc.

urlpatterns = [
    path("admin/", admin.site.urls),
    
    # Static Pages
    path('about/', About, name="about"),
    path('contact/', Contact, name="contact"),

    # Auth
    path('', Index, name='home'),
    path('admin_login/', Login, name="login"),
    path('logout/', Logout_admin, name='logout'),

    # Doctor
    path('add_doctor/', add_doctor, name='add_doctor'),
    path('view_doctor/', view_doctor, name='view_doctor'),
    
    path('add_patient/', add_patient, name='add_patient'),
path('view_patient/', view_patient, name='view_patient'),

path('add_appointment/', add_appointment, name='add_appointment'),
path('view_appointment/', view_appointment, name='view_appointment'),

path('edit-doctor/<int:pid>/', edit_doctor, name='edit_doctor'),
path('delete-doctor/<int:pid>/', delete_doctor, name='delete_doctor'),

path('edit-patient/<int:pid>/', edit_patient, name='edit_patient'),
path('delete-patient/<int:pid>/', delete_patient, name='delete_patient'),

path('edit-appointment/<int:pid>/', edit_appointment, name='edit_appointment'),
path('delete-appointment/<int:pid>/', delete_appointment, name='delete_appointment'),

path('dashboard/',dashboard, name='dashboard'),
path('generate-invoice/', patient_invoice, name='patient_invoice'),
path('generate-invoice/<int:pid>/', patient_invoice, name='patient_invoice_with_id'),

# urls.py
path('appointment/invoice/<int:patient_id>/', appointment_invoice, name='appointment_invoice'),


# urls.py
path('appointment/confirm/<int:id>/', confirm_appointment, name='confirm_appointment'),
path('appointment/reject/<int:id>/', reject_appointment, name='reject_appointment'),

    path('invoice/<int:patient_id>/', appointment_invoice, name='appointment_invoice'),

    path('appointment/edit/<int:appointment_id>/', edit_appointment, name='edit_appointment'),
    path('appointment/delete/<int:appointment_id>/', delete_appointment, name='delete_appointment'),






]
