from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from .models import Review
from .serializers import ReviewSerializer
from products.models import Product

class ProductReviewListCreateView(APIView):
    """GET -> product ke saare reviews (anyone) | POST -> naya review add karo (authenticated + ordered)"""
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        reviews = product.reviews.all()
        serializer = ReviewSerializer(reviews, many=True)
        return Response(
            {"message": "Product reviews", "count": reviews.count(), "data": serializer.data},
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
            {"message": "Review added successfully.", "data": serializer.data},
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
            {"message": "Review updated successfully.", "data": serializer.data},
            status=status.HTTP_200_OK
        )

    def delete(self, request, pk):
        review = self.get_object(pk, request.user)
        review.delete()
        return Response({"message": "Review deleted successfully."}, status=status.HTTP_200_OK)