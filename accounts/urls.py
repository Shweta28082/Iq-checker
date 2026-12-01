from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup, name="signup"),
    path("verify/", views.verify_otp, name="verify_otp"),
    path("verify/resend/", views.resend_otp, name="resend_otp"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("profile/add/<str:kind>/", views.add_contact, name="add_contact"),
]
