from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from care import views
urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("users/new/", views.add_user, name="add_user"),
    path("", views.dashboard, name="dashboard"),
    path("patients/", views.patients, name="patients"),
    path("patients/new/", views.patient_form, name="patient_new"),
    path("patients/<int:pk>/", views.patient_detail, name="patient"),
    path("patients/<int:pk>/edit/", views.patient_form, name="patient_edit"),
    path("patients/<int:pk>/add/<str:kind>/", views.add_record, name="add"),
]
