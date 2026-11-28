from django.urls import path
from .views import *

urlpatterns = [
    path('',home,name='home'),
    path('browse_profiles/',browse_profiles,name='browse_profiles'),
    path('profile_deetail/<int:pk>',profile_deetail,name='profile_deetail')
]