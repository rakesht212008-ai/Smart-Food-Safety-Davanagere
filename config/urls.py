from django.contrib import admin
from django.urls import path, include
from core.officer_views import protected_media
urlpatterns = [path('admin/', admin.site.urls), path('i18n/', include('django.conf.urls.i18n')), path('', include('core.urls'))]
urlpatterns += [path('media/<path:path>', protected_media)]
