from django.contrib import admin
from django.urls import include, path

from iqtest import views as iqtest_views

# The company website (company_site/) is served at the site root by WhiteNoise.
# The whole IQ Checker app lives under /iqcheck/.
iqcheck_patterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("payments.urls")),
    path("", include("iqtest.urls")),
]

urlpatterns = [
    # Google looks for ads.txt at the domain root, so it stays outside /iqcheck/.
    path("ads.txt", iqtest_views.ads_txt, name="ads_txt_root"),
    path("iqcheck/", include(iqcheck_patterns)),
]
