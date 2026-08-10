# from django.urls import path
# from .views import CartView, CartItemView, RemoveCartItemView, UpdateCartItemView, CheckoutView

# urlpatterns = [
#     path('', CartView.as_view(), name='view-cart'),
#     path('add/', CartItemView.as_view(), name='add-to-cart'),
#     path('item/<int:item_id>/update/', UpdateCartItemView.as_view(), name='update-cart-item'),
#     path('item/<int:item_id>/remove/', RemoveCartItemView.as_view(), name='remove-cart-item'),
#     path('checkout/', CheckoutView.as_view(), name='checkout'),
# ]




from django.urls import path
from .views import CartView, CartItemView, CartItemDetailView, CheckoutView

urlpatterns = [
    path('', CartView.as_view(), name='view-cart'),
    path('add/', CartItemView.as_view(), name='add-to-cart'),
    path('item/<int:item_id>/', CartItemDetailView.as_view(), name='cart-item-detail'),   # ⬅️ ek hi URL, GET+PATCH+DELETE
    path('checkout/', CheckoutView.as_view(), name='checkout'),
]