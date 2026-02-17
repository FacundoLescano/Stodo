from django.urls import path
from .views import generate_topic_view, history_view, favorite_toggle_view, favorites_list_view

urlpatterns = [
    path('generate/', generate_topic_view, name='generate_topic'),
    path('history/', history_view, name='history'),
    path('<int:topic_id>/favorite/', favorite_toggle_view, name='favorite_toggle'),
    path('favorites/', favorites_list_view, name='favorites_list'),
]
