from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
]

urlpatterns += i18n_patterns(
    path("", include("core.urls")),
    path("leads/", include("leads.urls")),
    path("demo/", include("demo.urls")),
    path("audit/", include("audit.urls")),
    prefix_default_language=True,
)
