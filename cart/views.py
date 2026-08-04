from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from products.models import Product
from django.http import Http404
from orders.serializers import OrderCreateSerializer

def get_user_cart_item(item_id, user):
    try:
        return CartItem.objects.get(id=item_id, cart__user=user)
    except CartItem.DoesNotExist:
        raise Http404("Cart item not found.")

def check_stock(product, quantity):
    if quantity <= 0:
        return "Quantity must be a positive integer."
    if quantity > product.stock:
        return f"Only {product.stock} items available in stock."
    return None

class CartView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(
            {"message": "Cart retrieved successfully", 
             "data": CartSerializer(cart).data},
              status=status.HTTP_200_OK
        )

class CartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        product_id = request.data.get('product')
        quantity = int(request.data.get('quantity', 1))
        
        product = get_object_or_404(Product, id=product_id)
        
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        new_quantity = quantity if created else item.quantity + quantity
        
        error = check_stock(product, new_quantity)
        if error:
            return Response(
                {"error": error},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        item.quantity = new_quantity
        item.save()
        return Response(
            {"message": "Item added to cart.", 
             "data": CartItemSerializer(item).data},
              status=status.HTTP_201_CREATED
        )

class RemoveCartItemView(APIView):
    permission_classes = [IsAuthenticated]    
    
    def delete(self, request, item_id):
        item = get_user_cart_item(item_id, request.user)
        item.delete()
        return Response(
            {"message": "Item removed from cart."}, 
            status=status.HTTP_200_OK
            )
        
class UpdateCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):
        item = get_user_cart_item(item_id, request.user)
        quantity = int(request.data.get('quantity', item.quantity))
        
        error = check_stock(item.product, quantity)
        if error:
            return Response(
                {"error": error},
                status=status.HTTP_400_BAD_REQUEST
            )
        item.quantity = quantity
        item.save()
        return Response(
            {"message": "Item updated in cart.", 
             "data": CartItemSerializer(item).data},
              status=status.HTTP_200_OK
        )

class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart = get_object_or_404(Cart, user=request.user)
        
        if not cart.items.exists():
            return Response(
                {"error": "Cart is empty."},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        items_payload = [
            {
                "products": item.product.id,
                "quantity": item.quantity
            } for item in cart.items.all()
        ]
        
        payload = {"items": items_payload}
        coupon_code = request.data.get('coupon_code')
        if coupon_code:
            payload['coupon_code'] = coupon_code
        
        order_serializer = OrderCreateSerializer(
            data=payload, 
            context={"request": request}
            )
        order_serializer.is_valid(raise_exception=True)
        order=order_serializer.save()
        cart.items.all().delete()  # Clear the cart after successful checkout

        # Order creation + coupon apply Orders module ke saath integrate hoga
        return Response(
            {"message": "Checkout successful.",
             "data": order_serializer.data},
            status=status.HTTP_201_CREATED
        )
        
        