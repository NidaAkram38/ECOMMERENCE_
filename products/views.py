from rest_framework.views import APIView
from django.db import models
from rest_framework import status
from rest_framework.response import Response
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer
from core.permissions import IsAdminOrReadOnly
from rest_framework.pagination import PageNumberPagination

class ProductListView(APIView):
    """GET -> list access by anyone all products with filter/search/ordering"""
    permission_classes = [IsAdminOrReadOnly]
    
    def get(self, request):
        try:
            products = Product.objects.all()
            params = request.query_params
            messages = []
                    
            category = params.get('category')
            if category:
                if not products.filter(category_id=category).exists():
                     messages.append(f"No products found in category '{category}'.")
                products = products.filter(category_id=category)
                        
            min_price = params.get('min_price')
            if min_price:
                if not products.filter(price__gte=min_price).exists():
                    messages.append(f"No products found with price above or equal to '{min_price}'.")
                products = products.filter(price__gte=min_price)
                        
            max_price = params.get('max_price')
            if max_price:
                if not products.filter(price__lte=max_price).exists():
                    messages.append(f"No products found with price below or equal to '{max_price}'.")
                products = products.filter(price__lte=max_price)
                        
            in_stock = params.get('in_stock')
            if in_stock is not None:
                if in_stock.lower() == 'true':
                    if not products.filter(stock__gt=0).exists():
                        messages.append("No products are currently in stock.")
                    products = products.filter(stock__gt=0)
                elif in_stock.lower() == 'false':
                    if not products.filter(stock=0).exists():
                        messages.append("All products are in stock.")
                    products = products.filter(stock=0)
                            
            search = params.get('search')
            if search:
                searched_products = products.filter(
                    models.Q(name__icontains=search) | 
                    models.Q(description__icontains=search) |
                    models.Q(category__name__icontains=search)
                            )
                if not searched_products.exists():
                    messages.append(f"No products found matching the search term '{search}'.")
                products = searched_products
                        
            ordering = params.get('ordering')
            ordering_map = {
                'price': 'price',
                '-price': '-price',
                'name': 'name',
                '-name': '-name',
                'stock': 'stock',
                '-stock': '-stock',
                'newest': '-created_at',
                '-newest': 'created_at'
            }
            if ordering in ordering_map:
                products = products.order_by(ordering_map[ordering])
            else:
                products = products.order_by('-created_at')  # Default ordering if none or invalid provided
                
            paginator = PageNumberPagination()
            paginator.page_size = 10
            page = paginator.paginate_queryset(products, request)
            serializer = ProductSerializer(page, many=True)
            
            return paginator.get_paginated_response({
                "messages": "List of products" if products.exists() else "No products found with the given filter.",
                "notes": messages,
                "data": serializer.data
            })
            # allowed_ordering_fields = ['price', '-price', 'name', '-name', 'stock', '-stock']
            # if ordering in allowed_ordering_fields:
            #     products = products.order_by(ordering)
                        
            # serializer = ProductSerializer(products, many=True)
            # response_data = {
            #     "messages": "List of products" if products.exists() else "No products found with the given filter.",
            #     "notes": messages,
            #     "count": products.count(),
            #     "data": serializer.data
            #         }
            # return Response(response_data, status=status.HTTP_200_OK)
        
        except Exception as e:
                return Response(
                    {"message": "Something went wrong while fetching products.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

class ProductCreateView(APIView):
    """POST -> create product by admin only"""
    permission_classes = [IsAdminOrReadOnly]
    
    def post(self, request):
        try:
            serializer = ProductSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response({"message": "Product Created", "data": serializer.data}, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response(
                {"message": "Something went wrong while creating the product.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
class ProductDetailView(APIView):
    """GET by anyone | PUT/PATCH/DELETE by admin only for specific product"""
    permission_classes = [IsAdminOrReadOnly]
    
    def get_object(self, pk):
        try:
            return Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return None
        
    def get(self, request, pk):
        product = self.get_object(pk)
        if not product:
            return Response({"message": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ProductSerializer(product)
        return Response({"message": "Product detail", "data": serializer.data}, status=status.HTTP_200_OK)
    
    def patch(self, request, pk):
        try:
            product = self.get_object(pk)
            if not product:
                return Response({"message": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
            
            serializer = ProductSerializer(product, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response({"message": "Product partially updated", "data": serializer.data}, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {"message": "Something went wrong while updating the product.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def delete(self, request, pk):
        try:
            product = self.get_object(pk)
            if not product:
                return Response({"message": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
            product.delete()
            return Response({"message": "Product deleted"}, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {"message": "Failed to delete the product.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class CategoryListView(APIView):
    """GET -> list access by anyone all categories"""
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response({"message": "List of categories", "data": serializer.data}, status=status.HTTP_200_OK)
    
class CategoryCreateView(APIView):
    """POST -> create category by admin only"""
    permission_classes = [IsAdminOrReadOnly]

    def post(self, request):
        try:
            serializer = CategorySerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response({"message": "Category Created", "data": serializer.data}, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response(
                {"message": "Failed to create the category.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class CategoryDetailView(APIView):
    """GET, PUT, PATCH, DELETE -> detail access for a specific category"""
    permission_classes = [IsAdminOrReadOnly]

    def get_object(self, pk):
        try:
            return Category.objects.get(pk=pk)
        except Category.DoesNotExist:
            return None

    def get(self, request, pk):
        category = self.get_object(pk)
        if not category:
            return Response({"message": "Category not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = CategorySerializer(category)
        return Response({"message": "Category detail", "data": serializer.data}, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        try:
            category = self.get_object(pk)
            if not category:
                return Response({"message": "Category not found."}, status=status.HTTP_404_NOT_FOUND)

            serializer = CategorySerializer(category, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response({"message": "Category partially updated", "data": serializer.data}, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {"message": "Failed to update the category.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, pk):
        try:
            category = self.get_object(pk)
            if not category:
                return Response({"message": "Category not found."}, status=status.HTTP_404_NOT_FOUND)
            category.delete()
            return Response({"message": "Category deleted"}, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {"message": "Failed to delete the category.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )