from django.urls import path

from .views import add_course, course_detail, course_list

urlpatterns = [
    path('', course_list, name='courses_list'),
    path('add/', add_course, name='add_course'),
    path('course/<slug:slug>/', course_detail, name='course_detail'),
]
