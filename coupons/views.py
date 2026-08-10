from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Coupon
from .serializers import CouponSerializer
from rest_framework.pagination import PageNumberPagination

class CouponListCreateView(APIView):
    """GET -> admin sab coupons dekhe | POST -> admin naya coupon banaye"""
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        coupons = Coupon.objects.all().order_by('-created_at')
        paginator = PageNumberPagination()
        paginator.page_size = 10
        page = paginator.paginate_queryset(coupons, request)
        serializer = CouponSerializer(page, many=True)
       
        return Response(
            {"message": "Coupons", 
             "count": paginator.page.paginator.count,
             "data": serializer.data}, 
            status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CouponSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Coupon created.", "data": serializer.data}, status=status.HTTP_201_CREATED)


class CouponDetailView(APIView):
    """PATCH/DELETE -> admin coupon manage kare"""
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        coupon = get_object_or_404(Coupon, pk=pk)
        serializer = CouponSerializer(coupon, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Coupon updated.", "data": serializer.data}, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        coupon = get_object_or_404(Coupon, pk=pk)
        coupon.delete()
        return Response({"message": "Coupon deleted."}, status=status.HTTP_200_OK)