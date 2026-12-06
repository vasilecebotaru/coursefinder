from django.db import models
from django.utils.text import slugify


class Course(models.Model):
    PLATFORM_CHOICES = [
        ('coursera', 'Coursera'),
        ('edX', 'edX'),
        ('udemy', 'Udemy'),
        ('youtube', 'Youtube'),
    ]

    DIFFICULTY_CHOICES = [
        ('beginer', 'Beginer'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    title = models.CharField(max_length=200)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    url = models.URLField(null=True)  # Добавить значение по умолчанию
    description = models.TextField(default="No description")  # Добавить значение по умолчанию
    is_free = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    difficulty = models.CharField(max_length=12, choices=DIFFICULTY_CHOICES)
    slug = models.SlugField(unique=True, blank=True)

    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
