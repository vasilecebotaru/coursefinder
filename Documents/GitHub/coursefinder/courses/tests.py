from django.test import TestCase
from django.urls import reverse

from .forms import CourseForm
from .models import Course


def make_course(**overrides):
    data = {
        'title': 'Sample Course',
        'platform': 'coursera',
        'url': 'https://example.com/sample-course',
        'description': 'A sample course description.',
        'is_free': True,
        'difficulty': 'beginer',
    }
    data.update(overrides)
    return Course.objects.create(**data)


class CourseModelTests(TestCase):
    def test_slug_is_auto_generated_from_title(self):
        course = make_course(title='Intro to Python')

        self.assertEqual(course.slug, 'intro-to-python')

    def test_slug_is_generated_on_save_not_only_in_memory(self):
        course = make_course(title='Advanced Django Web Development')

        course.refresh_from_db()
        self.assertEqual(course.slug, 'advanced-django-web-development')

    def test_explicit_slug_is_kept(self):
        course = make_course(title='Some Course Title', slug='my-custom-slug')

        self.assertEqual(course.slug, 'my-custom-slug')

        course.refresh_from_db()
        self.assertEqual(course.slug, 'my-custom-slug')

    def test_str_returns_title(self):
        course = make_course(title='Python for Everybody')

        self.assertEqual(str(course), 'Python for Everybody')


class CourseFormTests(TestCase):
    def test_valid_data(self):
        form = CourseForm(data={
            'title': 'Complete Python Bootcamp',
            'platform': 'udemy',
            'url': 'https://www.udemy.com/course/python-bootcamp/',
            'description': 'Learn Python from scratch.',
            'is_free': True,
            'difficulty': 'intermediate',
        })

        self.assertTrue(form.is_valid(), form.errors)

        course = form.save()
        self.assertEqual(course.title, 'Complete Python Bootcamp')
        self.assertEqual(course.slug, 'complete-python-bootcamp')

    def test_invalid_data_with_missing_title(self):
        form = CourseForm(data={
            'title': '',
            'platform': 'coursera',
            'url': 'https://example.com/course',
            'description': 'Description without a title.',
            'is_free': True,
            'difficulty': 'beginer',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_invalid_data_with_unknown_platform(self):
        form = CourseForm(data={
            'title': 'Unknown Platform Course',
            'platform': 'udacity',
            'url': 'https://example.com/course',
            'description': 'Platform that is not in the choices.',
            'is_free': True,
            'difficulty': 'advanced',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('platform', form.errors)

    def test_invalid_data_with_unknown_difficulty(self):
        form = CourseForm(data={
            'title': 'Unknown Difficulty Course',
            'platform': 'edX',
            'url': 'https://example.com/course',
            'description': 'Difficulty that is not in the choices.',
            'is_free': True,
            'difficulty': 'expert',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('difficulty', form.errors)


class CourseListViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.coursera_course = make_course(
            title='Python Basics',
            platform='coursera',
            difficulty='beginer',
            description='Learn programming fundamentals with Python.',
            is_free=True,
        )
        cls.edx_course = make_course(
            title='Advanced Django',
            platform='edX',
            difficulty='advanced',
            description='Master web development with Django.',
            is_free=False,
        )
        cls.udemy_course = make_course(
            title='Guitar Lessons',
            platform='udemy',
            difficulty='intermediate',
            description='Music theory and chords for beginners.',
            is_free=True,
        )

    def test_course_list_without_filters_returns_all_courses(self):
        response = self.client.get(reverse('courses_list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'courses/course_list.html')
        self.assertQuerySetEqual(
            response.context['courses'].order_by('id'),
            [self.coursera_course, self.edx_course, self.udemy_course],
        )

    def test_q_searches_title(self):
        response = self.client.get(reverse('courses_list'), {'q': 'python'})

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context['courses'], [self.coursera_course])

    def test_q_searches_description(self):
        response = self.client.get(reverse('courses_list'), {'q': 'music theory'})

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context['courses'], [self.udemy_course])

    def test_q_search_with_no_matches_returns_empty_list(self):
        response = self.client.get(reverse('courses_list'), {'q': 'quantum physics'})

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context['courses'], [])

    def test_filter_by_platform(self):
        response = self.client.get(reverse('courses_list'), {'platform': 'coursera'})

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context['courses'], [self.coursera_course])

    def test_filter_by_platform_edx(self):
        response = self.client.get(reverse('courses_list'), {'platform': 'edX'})

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context['courses'], [self.edx_course])

    def test_filter_by_difficulty(self):
        response = self.client.get(reverse('courses_list'), {'difficulty': 'advanced'})

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context['courses'], [self.edx_course])

    def test_filter_is_free_true(self):
        response = self.client.get(reverse('courses_list'), {'is_free': 'true'})

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(
            response.context['courses'].order_by('id'),
            [self.coursera_course, self.udemy_course],
        )

    def test_combined_filters(self):
        response = self.client.get(reverse('courses_list'), {
            'q': 'python',
            'platform': 'coursera',
            'difficulty': 'beginer',
            'is_free': 'true',
        })

        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context['courses'], [self.coursera_course])


class AddCourseViewTests(TestCase):
    def valid_post_data(self, **overrides):
        data = {
            'title': 'New Course From Form',
            'platform': 'youtube',
            'url': 'https://www.youtube.com/watch?v=example',
            'description': 'A course created through the form.',
            'is_free': True,
            'difficulty': 'advanced',
        }
        data.update(overrides)
        return data

    def test_get_renders_form(self):
        response = self.client.get(reverse('add_course'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'courses/add_course.html')
        self.assertIsInstance(response.context['form'], CourseForm)

    def test_valid_post_creates_course_and_redirects(self):
        response = self.client.post(reverse('add_course'), self.valid_post_data())

        self.assertTrue(Course.objects.filter(title='New Course From Form').exists())
        self.assertEqual(response.status_code, 302)

    def test_valid_post_creates_course_with_generated_slug(self):
        self.client.post(reverse('add_course'), self.valid_post_data())

        course = Course.objects.get(title='New Course From Form')
        self.assertEqual(course.slug, 'new-course-from-form')
        self.assertEqual(course.platform, 'youtube')
        self.assertEqual(course.difficulty, 'advanced')
        self.assertTrue(course.is_free)

    def test_invalid_post_rerenders_form_with_200(self):
        response = self.client.post(reverse('add_course'), self.valid_post_data(title=''))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'courses/add_course.html')
        self.assertIn('title', response.context['form'].errors)
        self.assertEqual(Course.objects.count(), 0)

    def test_invalid_post_with_unknown_platform_does_not_create_course(self):
        response = self.client.post(
            reverse('add_course'),
            self.valid_post_data(platform='udacity'),
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('platform', response.context['form'].errors)
        self.assertEqual(Course.objects.count(), 0)


class CourseDetailViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.course = make_course(
            title='Detail View Course',
            slug='detail-view-course',
        )

    def test_existing_slug_returns_200(self):
        response = self.client.get(
            reverse('course_detail', kwargs={'slug': self.course.slug}),
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'courses/course_detail.html')
        self.assertEqual(response.context['course'], self.course)

    def test_missing_slug_returns_404(self):
        response = self.client.get(
            reverse('course_detail', kwargs={'slug': 'does-not-exist'}),
        )

        self.assertEqual(response.status_code, 404)

    def test_detail_page_uses_slug_from_title(self):
        course = make_course(title='Slugged Detail Course')

        response = self.client.get(
            reverse('course_detail', kwargs={'slug': course.slug}),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['course'], course)
