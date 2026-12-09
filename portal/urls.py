from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('my-applications/', views.my_applications_view, name='my_applications'),
    path('applications/create/', views.create_application_view, name='create_application'),
    path('applications/<int:pk>/delete/', views.delete_application_view, name='delete_application'),
]