from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("ads.txt", views.ads_txt, name="ads_txt"),
    path("privacy/", views.legal_page("legal/privacy.html"), name="privacy"),
    path("terms/", views.legal_page("legal/terms.html"), name="terms"),
    path("refunds/", views.legal_page("legal/refunds.html"), name="refunds"),
    path("contact/", views.legal_page("legal/contact.html"), name="contact"),
    path("t/<uuid:token>/", views.start_test, name="start_test"),
    path("t/<uuid:token>/test/", views.take_test, name="take_test"),
    path("t/<uuid:token>/save/", views.save_answers, name="save_answers"),
    path("r/<uuid:token>/", views.result, name="result"),
]
