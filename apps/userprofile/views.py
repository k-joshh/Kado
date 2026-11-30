from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render
from apps.reports.models import HazardReport
from apps.feed.views import serialize_report


# loads profile page with paginated ongoing reports for staff or own reports for users
@login_required
def profile_view(request):
    if request.user.is_lgu_staff:
        # grabs all reports that arent resolved yet for staff
        reports_qs = (
            HazardReport.objects.exclude(status='RESOLVED')
            .prefetch_related('tags', 'images', 'updates__author', 'upvotes')
            .select_related('reporter')
            .order_by('-created_at')
        )
        section_title = "Ongoing Reports"
    else:
        # grabs only the logged-in user's own reports
        reports_qs = (
            HazardReport.objects.filter(reporter=request.user)
            .prefetch_related('tags', 'images', 'updates__author', 'upvotes')
            .select_related('reporter')
            .order_by('-created_at')
        )
        section_title = "My Reports"

    # splits the reports list into 5 per page
    paginator = Paginator(reports_qs, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    my_reports = [serialize_report(r, request.user) for r in page_obj.object_list]

    return render(request, 'userprofile/profile.html', {
        'my_reports': my_reports,
        'page_obj': page_obj,
        'reports_count': paginator.count,
        'section_title': section_title,
    })
