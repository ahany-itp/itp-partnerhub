from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from apps.accounts.views import dashboard_redirect

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", dashboard_redirect, name="home"),
    path("accounts/", include("apps.accounts.urls")),
    path("partner/", include(("apps.partners.urls_partner", "partners"), namespace="partners")),
    path("adminhub/", include(("apps.partners.urls_adminhub", "partners"), namespace="partners_admin")),
    path("catalog/", include("apps.catalog.urls")),
    path("leads/", include("apps.leads.urls")),
    path("opportunities/", include("apps.opportunities.urls")),
    path("deal-protection/", include("apps.deal_protection.urls")),
    path("pricing/", include("apps.pricing.urls")),
    path("technical-requests/", include("apps.technical_requests.urls")),
    path("renewals/", include("apps.renewals.urls")),
    path("resources/", include("apps.resources.urls")),
    path("reviews/", include("apps.reviews.urls")),
    path("reports/", include("apps.reports.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("audit/", include("apps.audit.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
