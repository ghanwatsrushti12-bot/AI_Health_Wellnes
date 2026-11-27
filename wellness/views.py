
from datetime import date, timedelta
from collections import Counter

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError, DatabaseError
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect
from django.conf import settings

from .models import (
    Profile,
    SymptomLog,
    MoodEntry,
    CycleRecord,
    ChatMessage,
)


PAGE_TEMPLATES = {
    '/login': 'login.html',
    '/register': 'register.html',
    '/': 'welcome.html',
    '/home': 'dashboard.html',
    '/symptoms/log': 'symptom_log.html',
    '/symptoms/history': 'symptom_history.html',
    '/girls': 'girls.html',
    '/boys': 'boys.html',
    '/analysis': 'analysis.html',
    '/correlation': 'correlation.html',
    '/wellness': 'wellness.html',
    '/chat': 'chat.html',
    '/reports': 'reports.html',
    '/profile': 'profile.html',
    '/education': 'education.html',
    '/about': 'about.html',
    '/help': 'help.html',
    '/offline': 'offline.html',
}


DISCLAIMER = (
    "This information is for general wellness purposes only "
    "and is not a medical diagnosis."
)

EMERGENCY_TEXT = (
    "If you experience severe or worsening symptoms, "
    "seek medical assistance."
)


SUGGESTIONS = {
    'general': {
        'icon': '💚',
        'title': 'Maintain a healthy routine',
        'short': 'Keep track of your symptoms and daily wellbeing.',
    },
    'rest': {
        'icon': '😴',
        'title': 'Take adequate rest',
        'short': 'Try to maintain a regular sleep routine.',
    },
    'stress': {
        'icon': '🧘',
        'title': 'Manage stress',
        'short': 'Try relaxation exercises and take regular breaks.',
    },
    'doctor': {
        'icon': '🩺',
        'title': 'Consider medical guidance',
        'short': 'Discuss persistent or severe symptoms with a doctor.',
    },
}


def build_analysis(user):
    today = date.today()
    start_date = today - timedelta(days=29)
    week_start = today - timedelta(days=6)

    symptoms = list(
        SymptomLog.objects.filter(
            user=user,
            log_date__gte=start_date,
            log_date__lte=today,
        ).order_by('-log_date')
    )

    moods = list(
        MoodEntry.objects.filter(
            user=user,
            entry_date__gte=start_date,
            entry_date__lte=today,
        ).order_by('-entry_date')
    )

    symptom_counter = Counter()
    logged_dates = set()

    for entry in symptoms:
        logged_dates.add(entry.log_date)

        for symptom in (entry.symptoms or '').split(','):
            symptom = symptom.strip()
            if symptom:
                symptom_counter[symptom] += 1

    observations = []

    for symptom, count in symptom_counter.most_common(5):
        observations.append({
            'title': f'{symptom} recorded {count} time(s)',
            'basis': (
                'This symptom appears in your saved records '
                'during the last 30 days.'
            ),
        })

    severity_entries = [
        entry for entry in symptoms
        if entry.log_date >= week_start
    ]

    severity_data = None

    if severity_entries:
        severity_values = [
            entry.severity for entry in severity_entries
        ]

        maximum = max(severity_values)
        average = round(
            sum(severity_values) / len(severity_values), 1
        )

        level = (
            'High' if maximum >= 4
            else 'Moderate' if maximum >= 3
            else 'Low'
        )

        severity_data = {
            'max': maximum,
            'avg': average,
            'count': len(severity_values),
            'level': level,
        }

    urgent = any(
        entry.severity >= 4
        for entry in severity_entries
    )

    recs = ['general']

    if urgent:
        recs.append('doctor')

    if moods:
        low_moods = [
            mood for mood in moods
            if (mood.mood or '').lower() in [
                'sad', 'stressed', 'anxious', 'low', 'angry'
            ]
        ]

        if low_moods:
            recs.append('stress')

        if any(
            mood.sleep_hours is not None
            and mood.sleep_hours < 7
            for mood in moods
        ):
            recs.append('rest')

    factors = []

    if moods:
        low_sleep_count = sum(
            1 for mood in moods
            if mood.sleep_hours is not None
            and mood.sleep_hours < 7
        )

        if low_sleep_count:
            factors.append({
                'label': 'Sleep',
                'tips': [
                    'Maintain a regular sleep schedule',
                    'Observe your sleep patterns',
                ],
            })

    return {
        'symptom_count': len(symptoms),
        'mood_count': len(moods),
        'days': 30,
        'has_data': bool(symptoms or moods),
        'urgent': urgent,
        'observations': observations,
        'factors': factors,
        'severity': severity_data,
        'recs': recs,
        'logged_days': len(logged_dates),
        'enough_for_patterns': len(logged_dates) >= 7,
    }


def page(request, path=None):
    path = path or request.path

    protected_pages = [
        '/home',
        '/symptoms/log',
        '/symptoms/history',
        '/girls',
        '/boys',
        '/analysis',
        '/correlation',
        '/wellness',
        '/chat',
        '/reports',
        '/profile',
    ]

    if (
        path in protected_pages
        and not request.user.is_authenticated
    ):
        return redirect('/login')

    template = PAGE_TEMPLATES.get(path, 'welcome.html')

    ctx = {
        'current_user': request.user,
        'request': request,
        'hide_nav': path in ['/', '/login', '/register'],
        'symptom_logs': [],
        'score': 78,
        'score_label': 'Good',
        'load_label': 'Low',
        'week_count': 0,
        'recent': [],
        'notes': [],
        'circ': 326.7,
        'sev': None,
        'DISCLAIMER': DISCLAIMER,
        'EMERGENCY_TEXT': EMERGENCY_TEXT,
        'suggestions': SUGGESTIONS,
    }

    if request.user.is_authenticated:
        try:
            profile, created = Profile.objects.get_or_create(
                user=request.user,
                defaults={
                    'name': (
                        request.user.get_full_name()
                        or request.user.username
                    )
                },
            )

            ctx['profile'] = profile
            ctx['p'] = profile

            ctx['counts'] = {
                'symptoms': SymptomLog.objects.filter(
                    user=request.user
                ).count(),
                'moods': MoodEntry.objects.filter(
                    user=request.user
                ).count(),
            }

            ctx['symptom_logs'] = list(
                SymptomLog.objects.filter(
                    user=request.user
                ).order_by('-log_date')[:10]
            )

        except DatabaseError:
            ctx['profile'] = None
            ctx['p'] = None
            ctx['counts'] = {
                'symptoms': 0,
                'moods': 0,
            }

    if path == '/analysis' and request.user.is_authenticated:
        ctx['a'] = build_analysis(request.user)

    if path == '/correlation' and request.user.is_authenticated:
        today = date.today()
        start_date = today - timedelta(days=29)

        mood_entries = MoodEntry.objects.filter(
            user=request.user,
            entry_date__gte=start_date,
            entry_date__lte=today,
        )

        ctx['logged'] = mood_entries.values(
            'entry_date'
        ).distinct().count()

        ctx['moods'] = mood_entries

        ctx['symptom_logs'] = SymptomLog.objects.filter(
            user=request.user,
            log_date__gte=start_date,
            log_date__lte=today,
        )

    return render(
        request,
        template,
        ctx,
        using='jinja2',
    )


def welcome(request):
    return page(request, '/')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if not email or not password:
            messages.error(
                request,
                'Please enter your email and password.',
            )
            return page(request, '/login')

        user = authenticate(
            request,
            username=email,
            password=password,
        )

        if user is not None:
            login(request, user)
            return redirect('/home')

        messages.error(
            request,
            'Incorrect email or password.',
        )

    return page(request, '/login')


def register_view(request):
    form = request.POST if request.method == 'POST' else {}

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        name = request.POST.get('name', '').strip()

        if not email or not password or not name:
            messages.error(
                request,
                'Please fill in all required fields.',
            )

        elif len(password) < 8:
            messages.error(
                request,
                'Password must contain at least 8 characters.',
            )

        elif User.objects.filter(username=email).exists():
            messages.error(
                request,
                'This email is already registered. Please log in.',
            )

        else:
            try:
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=name,
                )

                Profile.objects.get_or_create(
                    user=user,
                    defaults={'name': name},
                )

                login(request, user)
                return redirect('/home')

            except IntegrityError:
                messages.error(
                    request,
                    'This account already exists. Please log in.',
                )

    return render(
        request,
        'register.html',
        {
            'form': form,
            'current_user': request.user,
            'request': request,
            'hide_nav': True,
        },
        using='jinja2',
    )


def logout_view(request):
    logout(request)
    return redirect('/')


@login_required
def symptom_log_page(request):
    return render(
        request,
        'symptom_log.html',
        {
            'current_user': request.user,
            'request': request,
            'hide_nav': False,
        },
        using='jinja2',
    )


@login_required
def save_symptom(request):
    if request.method == 'POST':
        try:
            severity = int(request.POST.get('severity') or 1)
            severity = max(1, min(severity, 5))

            SymptomLog.objects.create(
                user=request.user,
                log_date=request.POST.get('log_date') or date.today(),
                symptoms=','.join(request.POST.getlist('symptoms')),
                severity=severity,
                notes=request.POST.get('notes', ''),
            )

            messages.success(
                request,
                'Your symptom entry has been saved.',
            )

        except (ValueError, TypeError):
            messages.error(
                request,
                'Please enter valid symptom information.',
            )

    return redirect('/symptoms/history')


@login_required
def api_symptoms(request):
    return JsonResponse({
        'symptoms': list(
            SymptomLog.objects.filter(
                user=request.user
            ).values(
                'id',
                'log_date',
                'symptoms',
                'severity',
                'notes',
            )
        )
    })


def manifest(request):
    path = (
        settings.BASE_DIR
        / 'wellness'
        / 'static'
        / 'manifest.json'
    )

    if not path.exists():
        return JsonResponse(
            {'error': 'Manifest file not found'},
            status=404,
        )

    return HttpResponse(
        path.read_text(encoding='utf-8'),
        content_type='application/manifest+json',
    )


def service_worker(request):
    path = (
        settings.BASE_DIR
        / 'wellness'
        / 'static'
        / 'service-worker.js'
    )

    if not path.exists():
        return HttpResponse(
            'Service worker not found',
            status=404,
        )

    return HttpResponse(
        path.read_text(encoding='utf-8'),
        content_type='application/javascript',
    )
