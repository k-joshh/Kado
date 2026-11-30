from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Subquery
from django.shortcuts import render
from django.utils import timezone
from apps.reports.models import HazardReport, HazardTag

# loads the home map with all hazard pins, recent 24h reports, and active filter tags
@login_required(login_url='login')
def home_view(request):
    past_24h = timezone.now() - timedelta(hours=24)
    recent_reports = (
        HazardReport.objects.filter(created_at__gte=past_24h)
        .prefetch_related('tags', 'images')
        .select_related('reporter')
        .order_by('-created_at')
    )

    all_reports = (
        HazardReport.objects.all()
        .prefetch_related('tags', 'images')
        .select_related('reporter')
        .order_by('-created_at')
    )

    # only grab tags that actually have reports attached
    tags = HazardTag.objects.filter(
        id__in=Subquery(HazardReport.tags.through.objects.values('hazardtag_id'))
    ).distinct().order_by('name')

    reports_data = [
        {
            'id': r.id,
            'title': r.title,
            'description': r.description,
            'location_name': r.location_name or f"{r.latitude:.4f}, {r.longitude:.4f}",
            'status': r.status,
            'status_display': r.get_status_display(),
            'latitude': float(r.latitude),
            'longitude': float(r.longitude),
            'tracking_token': r.tracking_token,
            'photo_url': r.hazard_photo.url if r.hazard_photo else (r.images.first().image.url if r.images.all() else None),
            'tags': [t.name for t in r.tags.all()],
            'created_at': r.created_at.strftime('%Y/%m/%d, %I:%M %p'),
        }
        for r in all_reports
    ]

    return render(request, 'home/home.html', {
        'recent_reports': recent_reports,
        'reports_data': reports_data,
        'tags': tags,
    })
