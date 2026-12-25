from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile, Patient, Symptom, Medication, Visit

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        exclude = ["user"]
        widgets = {"date_of_birth": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                   "address": forms.Textarea(attrs={"rows": 2}), "care_goals": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["doctor"].queryset = User.objects.filter(profile__role="doctor")

class AccountForm(UserCreationForm):
    first_name = forms.CharField()
    role = forms.ChoiceField(choices=Profile.ROLES)
    patient_record = forms.ModelChoiceField(Patient.objects.filter(user=None), required=False,
        help_text="Needed for patient accounts. Add the patient first.")

    def clean(self):
        data = super().clean()
        if data.get("role") == "patient" and not data.get("patient_record"):
            self.add_error("patient_record", "Choose this patient's record.")
        return data

    def save(self):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["first_name"]
        role = self.cleaned_data["role"]
        user.is_staff = user.is_superuser = role == "admin"
        user.save()
        Profile.objects.create(user=user, role=role)
        if role == "patient":
            record = self.cleaned_data["patient_record"]
            record.user = user
            record.save()
        return user

class SymptomForm(forms.ModelForm):
    class Meta:
        model = Symptom
        fields = ["pain", "notes"]

class MedicationForm(forms.ModelForm):
    class Meta:
        model = Medication
        exclude = ["patient"]

class VisitForm(forms.ModelForm):
    class Meta:
        model = Visit
        exclude = ["patient", "completed"]
        widgets = {"when": forms.DateTimeInput(attrs={"type": "datetime-local"})}

RECORD_FORMS = {"symptom": SymptomForm, "medication": MedicationForm, "visit": VisitForm}
