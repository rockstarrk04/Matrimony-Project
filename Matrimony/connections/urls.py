from django.urls import path
from .views import *

urlpatterns = [
    path('send_interest/<int:pk>',send_interest,name='send_interest'),
    path('received_interests/',received_interests,name='received_interests'),
    path('respond_interest/<int:pk>',respond_interest,name='respond_interest'),
    path('sent_interests/',sent_interests,name='sent_interests'),
    path('blocked_users/',blocked_users,name='blocked_users'),
    path('unblock_user/<int:pk>',unblock_user,name='unblock_user'),
    path('block_user/<int:pk>',block_user,name='block_user'),
    path('report_profile/<int:pk>',report_profile,name='report_profile'),
    path('partner_preferences/',partner_preferences,name='partner_preferences'),
    path('matches/',matches,name='matches')
]