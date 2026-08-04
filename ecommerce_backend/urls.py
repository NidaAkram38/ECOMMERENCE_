from django.contrib import admin
from django.conf.urls.static import static
from django.urls import path, include

from ecommerce_backend import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/accounts/', include('accounts.urls')),
    path('api/', include('products.urls')),
    path('api/', include('orders.urls')),
    path('api/cart/', include('cart.urls')),
    path('api/', include('reviews.urls')),
    path('api/', include('coupons.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
