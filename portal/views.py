from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render
from .forms import RegisterForm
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


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно.')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'portal/register.html', {'form': form})