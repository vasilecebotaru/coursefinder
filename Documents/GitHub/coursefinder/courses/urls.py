from django.urls import path
from .views import course_list, add_course, course_detail

urlpatterns = [
    path('', course_list, name='course_list'),
    path('add/', add_course, name='add_course'),
    path('course/<slug:slug>/', course_detail, name='course_detail'),
]
