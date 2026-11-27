from django.contrib import admin
from django.urls import path
from wellness import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.welcome, name='welcome'),

    path('login', views.login_view, name='login'),
    path('register', views.register_view, name='register'),
    path('logout', views.logout_view, name='logout'),

    path('home', views.page, {'path': '/home'}, name='home'),

    path('symptoms/log', views.symptom_log_page, name='symptom_log'),
    path('symptoms/save', views.save_symptom, name='save_symptom'),
    path('symptoms/history', views.page, {'path': '/symptoms/history'}, name='symptom_history'),

    path('girls', views.page, {'path': '/girls'}, name='girls'),
    path('boys', views.page, {'path': '/boys'}, name='boys'),
    path('analysis', views.page, {'path': '/analysis'}, name='analysis'),
    path('correlation', views.page, {'path': '/correlation'}, name='correlation'),
    path('wellness', views.page, {'path': '/wellness'}, name='wellness'),
    path('chat', views.page, {'path': '/chat'}, name='chat'),
    path('reports', views.page, {'path': '/reports'}, name='reports'),
    path('profile', views.page, {'path': '/profile'}, name='profile'),
    path('education', views.page, {'path': '/education'}, name='education'),
    path('about', views.page, {'path': '/about'}, name='about'),
    path('help', views.page, {'path': '/help'}, name='help'),
    path('offline', views.page, {'path': '/offline'}, name='offline'),

    path('manifest.json', views.manifest, name='manifest'),
    path('service-worker.js', views.service_worker, name='service_worker'),
    path('api/symptoms', views.api_symptoms, name='api_symptoms'),
]