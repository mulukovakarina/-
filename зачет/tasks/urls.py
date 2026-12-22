from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('history/', views.history, name='history'),
    path('history/open/<int:calculation_id>/', views.open_calculation, name='open_calculation'),
    path('history/delete/<int:calculation_id>/', views.delete_calculation, name='delete_calculation'),
]
