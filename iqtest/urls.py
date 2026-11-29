from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("test/", views.test_intro, name="test_intro"),
    path("test/start/", views.take_test, name="take_test"),
    path("result/<int:pk>/", views.result, name="result"),
    path("result/<int:pk>/delete/", views.delete_attempt, name="delete_attempt"),
]
