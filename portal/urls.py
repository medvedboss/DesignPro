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
    path('panel/', views.admin_panel_view, name='admin_panel'),
    path('panel/applications/<int:pk>/in-progress/', views.set_application_in_progress_view, name='set_application_in_progress'),
    path('panel/applications/<int:pk>/done/', views.set_application_done_view, name='set_application_done'),
    path('panel/categories/add/', views.add_category_view, name='add_category'),
    path('panel/categories/<int:pk>/delete/', views.delete_category_view, name='delete_category'),
]