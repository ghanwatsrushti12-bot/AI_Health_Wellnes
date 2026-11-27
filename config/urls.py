
from functools import partial

from django.contrib import admin
from django.urls import path
from wellness import views


urlpatterns = [
    path("admin/", admin.site.urls),

    # Welcome, login and registration
    path("", views.welcome, name="welcome"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),

    # Dashboard
    path(
        "home/",
        partial(views.page, path="/home"),
        name="home",
    ),

    # Symptoms
    path(
        "symptoms/log/",
        views.symptom_log_page,
        name="symptom_log",
    ),
    path("symptoms/save/", views.save_symptom, name="save_symptom"),
    path(
        "symptoms/history/",
        partial(views.page, path="/symptoms/history"),
        name="symptom_history",
    ),

    # Girls and boys health
    path(
        "girls/",
        partial(views.page, path="/girls"),
        name="girls",
    ),
    path(
        "boys/",
        partial(views.page, path="/boys"),
        name="boys",
    ),

    # Analysis and wellness
    path(
        "analysis/",
        partial(views.page, path="/analysis"),
        name="analysis",
    ),
    path(
        "correlation/",
        partial(views.page, path="/correlation"),
        name="correlation",
    ),
    path(
        "wellness/",
        partial(views.page, path="/wellness"),
        name="wellness",
    ),
    path(
        "chat/",
        partial(views.page, path="/chat"),
        name="chat",
    ),

    # Reports and profile
    path(
        "reports/",
        partial(views.page, path="/reports"),
        name="reports",
    ),
    path(
        "profile/",
        partial(views.page, path="/profile"),
        name="profile",
    ),
    path(
        "education/",
        partial(views.page, path="/education"),
        name="education",
    ),

    # Information pages
    path(
        "about/",
        partial(views.page, path="/about"),
        name="about",
    ),
    path(
        "help/",
        partial(views.page, path="/help"),
        name="help",
    ),
    path(
        "offline/",
        partial(views.page, path="/offline"),
        name="offline",
    ),

    # PWA files and API
    path("manifest.json", views.manifest, name="manifest"),
    path("service-worker.js", views.service_worker, name="service_worker"),
    path("api/symptoms/", views.api_symptoms, name="api_symptoms"),
]
