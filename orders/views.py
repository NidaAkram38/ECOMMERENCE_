# from rest_framework import generics, permissions, status
# from rest_framework.response import Response
# from django_filters.rest_framework import DjangoFilterBackend
# from .models import Order
# from .serializers import OrderSerializer, OrderCreateSerializer, OrderStatusUpdateSerializer
# from core.permissions import IsOwnerOrAdmin


# class OrderListCreateView(generics.ListCreateAPIView):
#     """GET -> user will see apne orders and admin: sabke | POST -> place new order"""
#     permission_classes = [permissions.IsAuthenticated]
#     filter_backends = [DjangoFilterBackend]
#     filterset_fields = ['status', 'user__username']

#     def get_queryset(self):
#         user = self.request.user
#         if user.is_staff:
#             return Order.objects.all()
#         return Order.objects.filter(user=user)

#     def get_serializer_class(self):
#         if self.request.method == 'POST':
#             return OrderCreateSerializer
#         return OrderSerializer


# class OrderDetailView(generics.RetrieveDestroyAPIView):
#     """GET -> single order detail | DELETE -> user cancancel order (owner/admin, sirf pending/processing)
#        user sirf apna order cancel kr sqta whereas admin can cancel any order"""
#     serializer_class = OrderSerializer
#     permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

#     def get_queryset(self):
#         user = self.request.user
#         if user.is_staff:
#             return Order.objects.all()
#         return Order.objects.filter(user=user)

#     def destroy(self, request, *args, **kwargs):
#         order = self.get_object()
#         if not order.can_cancel():
#             return Response(
#                 {"detail": f"Order cannot be canceled once it is '{order.status}'."},
#                 status=status.HTTP_400_BAD_REQUEST)

#         order.status = Order.STATUS_CANCELLED
#         order.save(update_fields=['status'])
#         return Response(OrderSerializer(order).data, status=status.HTTP_200_OK)


# class OrderStatusUpdateView(generics.UpdateAPIView):
#     """PATCH -> sirf admin order status badal sakta hai"""
#     queryset = Order.objects.all()
#     serializer_class = OrderStatusUpdateSerializer
#     permission_classes = [permissions.IsAdminUser]
#     http_method_names = ['patch']

#     def update(self, request, *args, **kwargs):
#         order = self.get_object()
#         serializer = self.get_serializer(order, data=request.data, partial=True)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response(OrderSerializer(order).data)




from rest_framework.views import APIView
from .models import Order
from .serializers import OrderSerializer, OrderCreateSerializer, OrderStatusUpdateSerializer
from core.permissions import IsOwnerOrAdmin
from rest_framework import permissions, status
from rest_framework.response import Response

class OrderListView(APIView):
    """GET -> user apne orders dekhega and admin: sabke | POST -> place new order"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        try:
            user = request.user
            if user.is_staff:
                orders = Order.objects.all()
            else:
                orders = Order.objects.filter(user=user)

            status_param = request.query_params.get('status')
            if status_param:
                orders = orders.filter(status=status_param)

            username_param = request.query_params.get('user__username')
            if username_param:
                if not user.is_staff:
                    return Response({"message": "Only admin can filter by username."}, status=status.HTTP_403_FORBIDDEN)
                orders = orders.filter(user__username=username_param)

            serializer = OrderSerializer(orders, many=True)
            return Response(
                {"message": "List of orders", "count": orders.count(), "data": serializer.data},
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            return Response(
                {"message": "Failed to retrieve orders.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
    # def post(self, request):
    #     return Response({"message": "POST is not allowed here. Use /orders/create/"}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
class OrderCreateView(APIView):
    """POST -> place new order"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            serializer = OrderCreateSerializer(data=request.data, context={'request': request})
            serializer.is_valid(raise_exception=True)
            order = serializer.save()
            return Response(
                {"message": "Order created successfully", "data": OrderSerializer(order).data},
                status=status.HTTP_201_CREATED
            )
        
        except Exception as e:
            return Response(
                {"message": "Failed to create order.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
    # def get(self, request):
    #     return Response({"message": "GET is not allowed here."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

class OrderDetailView(APIView):
    """GET -> single order detail | DELETE -> user can cancel order (owner/admin, sirf pending/processing)
       user sirf apna order cancel kr sqta whereas admin can cancel any order"""
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_object(self, pk, user):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return None
        # non-admin user sirf apna order dekh sake
        if not user.is_staff and order.user_id != user.id:
            return None
        return order

    def get(self, request, pk):
        try:
            order = self.get_object(pk, request.user)
            if not order:
                return Response({"message": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
            
            serializer = OrderSerializer(order)
            return Response(
                {"message": "Order detail", "data": serializer.data},
                status=status.HTTP_200_OK
            )
        
        except Exception as e:
            return Response(
                {"message": "Something went wrong while fetching order.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, pk):
        try:
            order = self.get_object(pk, request.user)
            if not order:
                return Response({"message": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
            
            if not order.can_cancel():
                return Response(
                    {"message": f"Order cannot be canceled once it is '{order.status}'."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            order.status = Order.STATUS_CANCELLED
            order.save(update_fields=['status'])
            return Response(
                {"message": "Order canceled successfully", 
                 "data": OrderSerializer(order).data}, 
                status=status.HTTP_200_OK
            )
        
        except Exception as e:
            return Response(
                {"message": "Failed to cancel the order.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        
    # def patch(self, request, pk):
    #     return Response({"message": "PATCH is not allowed here. Use /orders/<int:pk>/update_status/ for status update."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    # def put(self, request, pk):
    #     return Response({"message": "PUT is not allowed here."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
class OrderStatusUpdateView(APIView):
    """PATCH -> sirf admin order status badal sakta hai"""
    permission_classes = [permissions.IsAdminUser]

    def get_object(self, pk):
        try:
            order = Order.objects.get(pk=pk)
            return order
        except Order.DoesNotExist:
            return None
        
    def patch(self, request, pk):
        try:
            order = self.get_object(pk)
            if not order:
                return Response({"message": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

            serializer = OrderStatusUpdateSerializer(order, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(
                {"message": "Order status updated successfully", "data": OrderSerializer(order).data},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {"message": "Something went wrong while updating order status.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    # def get(self, request, pk):
    #     return Response({"message": "GET is not allowed here."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
   