from rest_framework.views import APIView
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from .models import Order, OrderStatusHistory
from .serializers import OrderSerializer, OrderCreateSerializer, OrderStatusUpdateSerializer, OrderStatusHistorySerializer
from core.permissions import IsOwnerOrAdmin

'''issue-> run separate queries for each item in the order, 
which can be inefficient for large orders.
sol-> use select_related and prefetch_related to optimize db 
queries and reduce the number of queries made.'''
# class OrderListView(APIView):
#     """GET -> user apne orders dekhega and admin: sabke | POST -> place new order"""
#     permission_classes = [permissions.IsAuthenticated]
    
#     def get(self, request):
#         try:
#             user = request.user
#             if user.is_staff:
#                 orders = Order.objects.all()
#             else:
#                 orders = Order.objects.filter(user=user)

#             status_param = request.query_params.get('status')
#             if status_param:
#                 orders = orders.filter(status=status_param)

#             username_param = request.query_params.get('user__username')
#             if username_param:
#                 if not user.is_staff:
#                     return Response({"message": "Only admin can filter by username."}, status=status.HTTP_403_FORBIDDEN)
#                 orders = orders.filter(user__username=username_param)

#             serializer = OrderSerializer(orders, many=True)
#             return Response(
#                 {"message": "List of orders", "count": orders.count(), "data": serializer.data},
#                 status=status.HTTP_200_OK
#             )
            
#         except Exception as e:
#             return Response(
#                 {"message": "Failed to retrieve orders.", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )



class OrderListView(APIView):
    """GET -> user apne orders dekhega and admin: sabke | POST -> place new order"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        try:
            user = request.user
            if user.is_staff:
                orders = Order.objects.all().select_related('user', 'coupon').prefetch_related('order_items__product')
            else:
                orders = Order.objects.filter(user=user).select_related('user', 'coupon').prefetch_related('order_items__product')

            status_param = request.query_params.get('status')
            if status_param:
                orders = orders.filter(status=status_param)

            username_param = request.query_params.get('user__username')
            if username_param:
                if not user.is_staff:
                    return Response(
                        {"message": "Only admin can filter by username."}, 
                        status=status.HTTP_403_FORBIDDEN)
                orders = orders.filter(user__username=username_param)

            paginator = PageNumberPagination()                        
            paginator.page_size = 10
            page = paginator.paginate_queryset(orders, request)
            serializer = OrderSerializer(page, many=True)

            return paginator.get_paginated_response({
                "message": "List of orders",
                "data": serializer.data
            })
            
        except Exception as e:
            return Response(
                {"message": "Failed to retrieve orders.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
class OrderCreateView(APIView):
    """POST -> place new order"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            {"message": "Order created successfully", "data": OrderSerializer(order).data},
            status=status.HTTP_201_CREATED
        )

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
                {"message": "Order detail", **serializer.data},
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
                return Response(
                    {"message": "Order not found."}, 
                    status=status.HTTP_404_NOT_FOUND
                    )
            
            if not order.can_cancel():
                return Response(
                    {"message": f"Order cannot be canceled once it is '{order.status}'."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            order.status = Order.STATUS_CANCELLED
            order.save(update_fields=['status'])
            
            OrderStatusHistory.objects.create(
                order=order,
                status=order.status,
                changed_by=request.user
            )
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
    
class OrderStatusUpdateView(APIView):
    """PATCH -> sirf admin order status badal sakta hai"""
    permission_classes = [permissions.IsAdminUser]

    def get_object(self, pk):
        try:
            return Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return None

    def patch(self, request, pk):
        order = self.get_object(pk)
        if not order:
            return Response({"message": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = OrderStatusUpdateSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        OrderStatusHistory.objects.create(order=order, status=order.status, changed_by=request.user)

        return Response(
            {"message": "Order status updated successfully", **OrderSerializer(order).data},
            status=status.HTTP_200_OK
        )
    
class OrderStatusHistoryView(APIView):
    """GET -> order ki poori status history (owner ya admin dono dekh sakte hain)"""
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_object(self, pk, user):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return None
        if not user.is_staff and order.user_id != user.id:
            return None
        return order

    def get(self, request, pk):
        order = self.get_object(pk, request.user)
        if not order:
            return Response(
                {"message": "Order not found."}, 
                status=status.HTTP_404_NOT_FOUND)

        history = order.status_history.all()
        serializer = OrderStatusHistorySerializer(history, many=True)
        return Response(
            {"message": "Order status history", "data": serializer.data},
            status=status.HTTP_200_OK
        )
   
