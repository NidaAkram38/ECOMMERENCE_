# from rest_framework.routers import DefaultRouter
# from .views import OrderViewSet

# router = DefaultRouter()
# router.register('orders', OrderViewSet, basename='order')

# urlpatterns = router.urls


from django.urls import path
from .views import (
    OrderListView, 
    OrderCreateView,
    OrderDetailView, 
    OrderStatusUpdateView
    )

urlpatterns = [
    path('orders/', OrderListView.as_view(), name='order-list'),
    path('orders/create/', OrderCreateView.as_view(), name='order-create'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('orders/<int:pk>/update_status/', OrderStatusUpdateView.as_view(), name='order-update-status'),
]