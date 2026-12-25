from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .forms import PatientForm, AccountForm, RECORD_FORMS
from .models import Patient, Visit
from .roles import role_of

CAN_ADD = {"symptom": {"admin", "doctor", "staff", "patient"},
           "medication": {"admin", "doctor"},
           "visit": {"admin", "doctor", "staff"}}

def allow(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if role_of(request.user) not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapper
    return decorator

def visible(user):
    """The only patients this user may see."""
    role = role_of(user)
    if role in ("admin", "staff"):
        return Patient.objects.all()
    if role == "doctor":
        return Patient.objects.filter(doctor=user)
    if role == "patient":
        return Patient.objects.filter(user=user)
    return Patient.objects.none()

@allow("admin", "doctor", "staff", "patient")
def dashboard(request):
    if role_of(request.user) == "patient":
        return redirect("patient", get_object_or_404(visible(request.user)).pk)
    active = visible(request.user).filter(active=True)
    alerts = []
    for p in active.prefetch_related("symptoms"):
        latest = next(iter(p.symptoms.all()), None)
        if latest and latest.pain >= 7:
            alerts.append((p, latest))
    alerts.sort(key=lambda a: -a[1].pain)
    visits = Visit.objects.filter(completed=False, patient__in=active).select_related("patient")
    return render(request, "care/dashboard.html", {"total": active.count(), "alerts": alerts,
        "overdue": visits.filter(when__lt=timezone.now()), "upcoming": visits.filter(when__gte=timezone.now())[:10]})

@allow("admin", "doctor", "staff")
def patients(request):
    return render(request, "care/patients.html", {"patients": visible(request.user)})

@allow("admin", "doctor", "staff", "patient")
def patient_detail(request, pk):
    return render(request, "care/detail.html", {"p": get_object_or_404(visible(request.user), pk=pk)})

@allow("admin", "doctor", "staff")
def patient_form(request, pk=None):
    role = role_of(request.user)
    if not pk and role == "doctor":
        raise PermissionDenied
    patient = get_object_or_404(visible(request.user), pk=pk) if pk else None
    form = PatientForm(request.POST or None, instance=patient)
    if role == "doctor":
        del form.fields["doctor"]
    if form.is_valid():
        saved = form.save()
        messages.success(request, "Patient saved.")
        return redirect("patient", saved.pk)
    return render(request, "care/form.html", {"form": form, "title": "Edit patient" if pk else "Add patient"})

@allow("admin", "doctor", "staff", "patient")
def add_record(request, pk, kind):
    if kind not in RECORD_FORMS:
        raise Http404
    if role_of(request.user) not in CAN_ADD[kind]:
        raise PermissionDenied
    patient = get_object_or_404(visible(request.user), pk=pk)
    form = RECORD_FORMS[kind](request.POST or None)
    if form.is_valid():
        record = form.save(commit=False)
        record.patient = patient
        record.save()
        messages.success(request, f"{kind.title()} saved.")
        return redirect("patient", pk)
    note = ""
    if kind == "symptom" and role_of(request.user) == "patient":
        note = "This is not checked all the time. For severe or sudden symptoms, call your care team or emergency services now."
    return render(request, "care/form.html", {"form": form, "title": f"Add {kind} for {patient}", "note": note})

@allow("admin")
def add_user(request):
    form = AccountForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        messages.success(request, f"Account created for {user.username}.")
        return redirect("add_user")
    return render(request, "care/form.html", {"form": form, "title": "Add user"})
