import os
import django
from django.urls import get_resolver, URLPattern, URLResolver

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crash_report_project.settings')
django.setup()

def print_urls(patterns, prefix=''):
    for pattern in patterns:
        if isinstance(pattern, URLPattern):
            full_url = prefix + str(pattern.pattern)
            if 'download-csv' in full_url:
                print(f"FOUND: {full_url}")
        elif isinstance(pattern, URLResolver):
            print_urls(pattern.url_patterns, prefix + str(pattern.pattern))

resolver = get_resolver()
print_urls(resolver.url_patterns)
