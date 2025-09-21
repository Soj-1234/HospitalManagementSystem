from django.db import models

class Doctor(models.Model):
    name = models.CharField(max_length=50)
    age = models.IntegerField()
    specialization = models.CharField(max_length=100)
    experience = models.IntegerField(help_text="Experience in years")
    fee = models.IntegerField()
    phone_no = models.CharField(max_length=15)

    def __str__(self):
        return self.name

class Patient(models.Model):
    name = models.CharField(max_length=50)
    gender = models.CharField(max_length=10)
    phone = models.CharField(null=True, blank=True,max_length=15)  
    address = models.CharField(max_length=150)
    email = models.EmailField(null=True, blank=True) 
    problem = models.CharField(max_length=200, null=True, blank=True)  
    


    def __str__(self):
        return self.name

class Appointment(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, choices=[('Pending', 'Pending'), ('Confirmed', 'Confirmed')], default='Pending')

    def __str__(self):
        return f"{self.patient.name} with {self.doctor.name} on {self.date}"
