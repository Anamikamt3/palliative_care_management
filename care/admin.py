from django.contrib import admin
from .models import Profile, Patient, Symptom, Medication, Visit
admin.site.register([Profile, Patient, Symptom, Medication, Visit])
