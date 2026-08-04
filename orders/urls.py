from django.urls import path
from .views import (
    OrderListView, 
    OrderCreateView,
    OrderDetailView,
    OrderStatusHistoryView, 
    OrderStatusUpdateView
    )

urlpatterns = [
    path('orders/', OrderListView.as_view(), name='order-list'),
    path('orders/create/', OrderCreateView.as_view(), name='order-create'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('orders/<int:pk>/update_status/', OrderStatusUpdateView.as_view(), name='order-update-status'),
    path('orders/<int:pk>/status-history/', OrderStatusHistoryView.as_view(), name='order-status-history'), 
]