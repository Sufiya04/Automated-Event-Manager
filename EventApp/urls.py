from django.urls import path
from .views import *

urlpatterns= [
    path('home', home),
    path('about', about),
    path('register', register),
    path('signup', signup, name='signup'),
    path('login', login_view, name='login'),
    path('organizer', organizer, name='organizer'),
    path('participant', participant, name='participant'),
    path('volunteer', volunteer, name= 'volunteer'),
    path('create_event', create_event, name='create_event'),
    path('register_event/<int:event_id>/', register_event, name='register_event'),
    path('notifications', notifications, name='notifications'),
    path('my_registrations', my_registrations, name='my_registrations'),
    path('scan_qr', scan_qr, name='scan_qr'),
    path('attendance', attendance, name='attendance'),
    path('logout', logout_view, name='logout')
]