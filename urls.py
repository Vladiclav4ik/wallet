from django.urls import path
from .views import *

# app_name = 'cal'
urlpatterns = [
    path('', account, name='account'),
    path('home/', main, name='home'),
    path('signout/', signout, name='logout'),
    path('about/', about, name='we'),
    path('calendar/', calendar_view, name='calendar'),
    path('goals/', goals, name='goals'),
    path('delete_item/<int:id>/', delete_item, name='delete_item')
]