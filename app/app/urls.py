from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from coderedcms import admin_urls as coderedadmin_urls
from coderedcms import search_urls as coderedsearch_urls
from coderedcms import urls as codered_urls
from wagtail.documents import urls as wagtaildocs_urls

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('admin/', include(coderedadmin_urls)),
    path('docs/', include(wagtaildocs_urls)),
    path('search/', include(coderedsearch_urls)),
    path('', include(codered_urls)),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
