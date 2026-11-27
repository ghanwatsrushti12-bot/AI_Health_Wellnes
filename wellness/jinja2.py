
from datetime import date, datetime
from django.middleware.csrf import get_token
from django.template.context_processors import csrf
from jinja2 import Environment
from django.templatetags.static import static
from django.urls import reverse


ENDPOINTS = {
    'main.welcome': 'welcome',
    'main.home': 'home',
    'main.symptom_edit': 'symptom_log',
    'main.symptom_log': 'symptom_log',
    'main.symptom_history': 'symptom_history',
    'main.mood': 'correlation',
    'main.correlation': 'correlation',
    'main.girls_tracking': 'girls',
    'main.girls_cycle': 'girls',
    'main.girls': 'girls',
    'main.boys': 'boys',
    'main.analysis': 'analysis',
    'main.suggestion_update': 'wellness',
    'main.wellness': 'wellness',
    'main.chat': 'chat',
    'main.manifest': 'manifest',
    'main.service_worker': 'service_worker',
    'main.offline': 'offline',

    'auth.login': 'login',
    'auth.register': 'register',
    'auth.logout': 'logout',

    'reports.reports': 'reports',

    'profile.profile': 'profile',
    'profile.about': 'about',
    'profile.help_page': 'help',

    'content.education': 'education',
}


def fmtdate(value):
    if isinstance(value, str):
        try:
            value = date.fromisoformat(value)
        except ValueError:
            return value

    if isinstance(value, (date, datetime)):
        return value.strftime("%d %b %Y")

    return value


def environment(**options):
    env = Environment(**options)
    env.globals['csrf_token'] = None
    # Custom date filter
    env.filters['fmtdate'] = fmtdate

    # Flask-style URL function for Django
    def url_for(endpoint, **kwargs):
        if endpoint == 'static':
            return static(kwargs.get('filename', ''))

        name = ENDPOINTS.get(
            endpoint,
            endpoint.replace('.', '_')
        )

        try:
            return reverse(name, kwargs=kwargs or None)
        except Exception:
            return '/'

    env.globals.update({
        'url_for': url_for,

        'app_name': 'AI-Based Personal Health & Wellness Assistant',

        'public_url': 'http://127.0.0.1:8000',

        'share_text': 'AI-Based Personal Health & Wellness Assistant',

        'wa_link': (
            'https://wa.me/?text=AI%20Based%20Personal%20Health'
            '%20and%20Wellness%20Assistant'
        ),

        'DISCLAIMER': (
            'This assistant provides general wellness information only '
            'and is not a medical diagnosis.'
        ),

        'EMERGENCY_TEXT': (
            'For urgent symptoms, contact local emergency services '
            'or a qualified healthcare professional.'
        ),

        'get_flashed_messages': lambda with_categories=False: [],
    })

    return env
