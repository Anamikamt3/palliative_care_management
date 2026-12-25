from django.conf import settings
from django.core.validators import MaxValueValidator
from django.db import models
from django.utils import timezone

class Profile(models.Model):
    ROLES = [("admin", "Admin"), ("doctor", "Doctor"), ("staff", "Staff"), ("patient", "Patient")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLES)
    def __str__(self):
        return f"{self.user} ({self.role})"

class Patient(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="patient_record")
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned")
    name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    diagnosis = models.CharField(max_length=200)
    caregiver_name = models.CharField(max_length=100, blank=True)
    caregiver_phone = models.CharField(max_length=20, blank=True)
    allergies = models.CharField(max_length=200, blank=True)
    care_goals = models.TextField("Care goals and patient wishes", blank=True)
    active = models.BooleanField("Currently under care", default=True)
    class Meta:
        ordering = ["name"]
    def __str__(self):
        return self.name

class Symptom(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="symptoms")
    recorded_at = models.DateTimeField(default=timezone.now)
    pain = models.PositiveSmallIntegerField("Pain score (0-10)", validators=[MaxValueValidator(10)])
    notes = models.TextField("Other symptoms and notes", blank=True)
    class Meta:
        ordering = ["-recorded_at"]

class Medication(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="medications")
    name = models.CharField(max_length=100)
    dose = models.CharField(max_length=60)
    frequency = models.CharField(max_length=60)
    active = models.BooleanField(default=True)

class Visit(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="visits")
    when = models.DateTimeField()
    staff_name = models.CharField(max_length=100)
    purpose = models.CharField(max_length=200)
    completed = models.BooleanField(default=False)
    class Meta:
        ordering = ["when"]
