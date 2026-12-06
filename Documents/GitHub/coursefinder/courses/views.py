from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CourseForm
from .models import Course


def course_list(request):
    query = request.GET.get('q')

    platform = request.GET.get('platform')
    difficulty = request.GET.get('difficulty')
    is_free = request.GET.get('is_free')

    courses = Course.objects.all()

    if query:
        courses = courses.filter(Q(title__icontains=query) | Q(description__icontains=query))

    if platform:
        courses = courses.filter(platform=platform)
    if difficulty:
        courses = courses.filter(difficulty=difficulty)
    if is_free == 'true':
        courses = courses.filter(is_free=True)

    context = {
        'courses': courses,
    }

    return render(request, 'courses/course_list.html', context)

def add_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('courses_list')
    else:
        form = CourseForm()

    return render(request, 'courses/add_course.html', {'form': form})

def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug)
    return render(request, 'courses/course_detail.html', {'course': course})

