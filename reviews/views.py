# from rest_framework import status
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
# from django.shortcuts import get_object_or_404
# from .models import Review
# from .serializers import ReviewSerializer
# from products.models import Product
# from rest_framework.pagination import PageNumberPagination

# class ProductReviewListCreateView(APIView):
#     """GET -> product ke saare reviews (anyone) | POST -> naya review add karo (authenticated + ordered)"""
#     permission_classes = [IsAuthenticatedOrReadOnly]

#     def get(self, request, product_id):
#         product = get_object_or_404(Product, id=product_id)
#         reviews = product.reviews.select_related('user').all()
        
#         paginator = PageNumberPagination()
#         paginator.page_size = 10  # Set the number of reviews per page
#         page = paginator.paginate_queryset(reviews, request)
#         serializer = ReviewSerializer(page, many=True)
        
#         count = reviews.count()    ##1st calculate the count of reviews for the product
#         serializer = ReviewSerializer(reviews, many=True)   ##evaluate after the count calculation
#         return Response(
#             {"message": "Product reviews", 
#              "count": count, 
#              **serializer.data},
#             status=status.HTTP_200_OK
#         )

#     def post(self, request, product_id):
#         product = get_object_or_404(Product, id=product_id)

#         if Review.objects.filter(product=product, user=request.user).exists():
#             return Response(
#                 {"error": "You have already reviewed this product. Use update instead."},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         serializer = ReviewSerializer(data={**request.data, "product": product.id}, context={"request": request})
#         serializer.is_valid(raise_exception=True)
#         serializer.save(user=request.user, product=product)
#         return Response(
#             {"message": "Review added successfully.", 
#              **serializer.data},
#             status=status.HTTP_201_CREATED
#         )

# class ReviewDetailView(APIView):
#     """PATCH -> apna review update karo | DELETE -> apna review delete karo"""
#     permission_classes = [IsAuthenticated]

#     def get_object(self, pk, user):
#         return get_object_or_404(Review, pk=pk, user=user)

#     def patch(self, request, pk):
#         review = self.get_object(pk, request.user)
#         serializer = ReviewSerializer(review, data=request.data, partial=True, context={"request": request})
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response(
#             {"message": "Review updated successfully.", 
#              **serializer.data},
#             status=status.HTTP_200_OK
#         )

#     def delete(self, request, pk):
#         review = self.get_object(pk, request.user)
#         review.delete()
#         return Response({
#             "message": "Review deleted successfully."}, 
#             status=status.HTTP_200_OK
#             )








from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from .models import Review
from .serializers import ReviewSerializer
from products.models import Product
from rest_framework.pagination import PageNumberPagination


class ProductReviewListCreateView(APIView):
    """GET -> product ke saare reviews (anyone) | POST -> naya review add karo (authenticated + ordered)"""
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        reviews = product.reviews.select_related('user').all()

        paginator = PageNumberPagination()
        paginator.page_size = 10
        page = paginator.paginate_queryset(reviews, request)
        serializer = ReviewSerializer(page, many=True)

        # return paginator.get_paginated_response({
        #     "message": "Product reviews",
        #     "data": serializer.data
        # })
        
        return Response(
            {"count": paginator.page.paginator.count,
            "message": "Product reviews",  
             "data": serializer.data},
            status=status.HTTP_200_OK
        )

    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)

        if Review.objects.filter(product=product, user=request.user).exists():
            return Response(
                {"error": "You have already reviewed this product. Use update instead."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = ReviewSerializer(data={**request.data, "product": product.id}, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user, product=product)
        return Response(
            {"message": "Review added successfully.", **serializer.data},
            status=status.HTTP_201_CREATED
        )


class ReviewDetailView(APIView):
    """PATCH -> apna review update karo | DELETE -> apna review delete karo"""
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, user):
        return get_object_or_404(Review, pk=pk, user=user)

    def patch(self, request, pk):
        review = self.get_object(pk, request.user)
        serializer = ReviewSerializer(review, data=request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Review updated successfully.", **serializer.data},
            status=status.HTTP_200_OK
        )

    def delete(self, request, pk):
        review = self.get_object(pk, request.user)
        review.delete()
        return Response({"message": "Review deleted successfully."}, status=status.HTTP_200_OK)