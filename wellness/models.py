from django.conf import settings
from django.db import models
class Profile(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='wellness_profile')
    name=models.CharField(max_length=80,blank=True); age=models.PositiveIntegerField(null=True,blank=True); gender=models.CharField(max_length=40,blank=True)
    cycle_tracking=models.BooleanField(default=False)
class SymptomLog(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='symptom_logs')
    log_date=models.DateField(); symptoms=models.CharField(max_length=300); severity=models.PositiveSmallIntegerField(); notes=models.CharField(max_length=1000,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
class MoodEntry(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); entry_date=models.DateField(); mood=models.CharField(max_length=20); sleep_hours=models.FloatField(null=True,blank=True); notes=models.CharField(max_length=500,blank=True)
class CycleRecord(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); start_date=models.DateField(); period_length=models.PositiveSmallIntegerField(default=5); cycle_length=models.PositiveSmallIntegerField(default=28); flow=models.CharField(max_length=10,default='medium'); notes=models.CharField(max_length=500,blank=True)
class ChatMessage(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE); role=models.CharField(max_length=10); text=models.TextField(); created_at=models.DateTimeField(auto_now_add=True)
