from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    name = models.CharField(max_length=100)
    lastname = models.CharField(max_length=100)
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'name', 'lastname']

    def __str__(self):
        return self.email


class TopicStudy(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='topics')
    prompt = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    favorited_by = models.ManyToManyField(User, related_name='favorite_topics', blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.prompt[:50]} - {self.user.email}'


class TopicPart(models.Model):
    topic = models.ForeignKey(TopicStudy, on_delete=models.CASCADE, related_name='parts')
    part_number = models.PositiveIntegerField()
    title = models.CharField(max_length=255)
    content = models.TextField()

    class Meta:
        ordering = ['part_number']

    def __str__(self):
        return f'Parte {self.part_number}: {self.title}'
