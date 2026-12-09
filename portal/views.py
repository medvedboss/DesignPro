from django.shortcuts import render
from .models import Application


def home(request):
    completed_applications = Application.objects.filter(
        status=Application.STATUS_DONE
    ).select_related('category').order_by('-created_at')[:4]

    in_progress_count = Application.objects.filter(
        status=Application.STATUS_IN_PROGRESS
    ).count()

    context = {
        'completed_applications': completed_applications,
        'in_progress_count': in_progress_count,
    }
    return render(request, 'portal/home.html', context)