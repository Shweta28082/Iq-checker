from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("ads.txt", views.ads_txt, name="ads_txt"),
    path("privacy/", views.legal_page("legal/privacy.html"), name="privacy"),
    path("terms/", views.legal_page("legal/terms.html"), name="terms"),
    path("refunds/", views.legal_page("legal/refunds.html"), name="refunds"),
    path("contact/", views.legal_page("legal/contact.html"), name="contact"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("test/", views.test_intro, name="test_intro"),
    path("test/start/", views.take_test, name="take_test"),
    path("test/save/", views.save_answers, name="save_answers"),
    path("result/<int:pk>/", views.result, name="result"),
    path("result/<int:pk>/delete/", views.delete_attempt, name="delete_attempt"),
]
