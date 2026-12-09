from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ApplicationCreateForm, RegisterForm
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


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('home')
    else:
        form = AuthenticationForm(request)

    form.fields['username'].label = 'Логин'
    form.fields['password'].label = 'Пароль'
    form.fields['username'].widget.attrs.update({'class': 'form-control'})
    form.fields['password'].widget.attrs.update({'class': 'form-control'})

    return render(request, 'portal/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('home')

@login_required
def my_applications_view(request):
    selected_status = request.GET.get('status', '')
    applications = Application.objects.filter(
        user=request.user
    ).select_related('category').order_by('-created_at')

    valid_statuses = {code for code, _ in Application.STATUS_CHOICES}
    if selected_status in valid_statuses:
        applications = applications.filter(status=selected_status)
    else:
        selected_status = ''

    context = {
        'applications': applications,
        'selected_status': selected_status,
        'status_choices': Application.STATUS_CHOICES,
    }
    return render(request, 'portal/my_applications.html', context)


@login_required
@require_POST
def delete_application_view(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    if application.status != Application.STATUS_NEW:
        messages.error(request, 'Удалить можно только заявку в статусе «Новая».')
        return redirect('my_applications')

    application.delete()
    messages.success(request, 'Заявка успешно удалена.')
    return redirect('my_applications')

@login_required
def create_application_view(request):
    if request.method == 'POST':
        form = ApplicationCreateForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.status = Application.STATUS_NEW
            application.save()
            messages.success(request, 'Заявка успешно создана.')
            return redirect('my_applications')
    else:
        form = ApplicationCreateForm()

    return render(request, 'portal/create_application.html', {'form': form})