from rest_framework import serializers
from .models import Product, Category
from django.db.models import Avg

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            'id', 
            'name'
            ]
        
class ProductSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), required=False, allow_null=True
    )
    category_name = serializers.CharField(source='category.name', read_only=True)
    average_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'description',
            'price',
            'stock',
            'image',
            'category',
            'category_name',
            'created_at',
            'updated_at',
            'average_rating'
        ]
        read_only_fields = ['created_at', 'updated_at']
        
        '''issue-> ProductListView jab 10 products serialize karti hai, 
        to har product ke liye get_average_rating() call karta hai, 
        aur ye method har baar alag aggregate() query DB ko bhejta hai.
        10 products = 10 extra queries sirf rating ke liye.
        sol-> felixible serializer'''
        
    # def get_average_rating(self, obj):
    #     average = obj.reviews.aggregate(Avg('rating'))['rating__avg']
    #     return round(average, 1) if average is not None else None
        
    def get_average_rating(self, obj):
        # Use pre-calculated average rating if available
        if hasattr(obj, 'average_rating'):      ##check if the object is already annotated?
            average = obj.average_rating        ##fast path — DB se already calculated value
        else:
            # Fallback to calculating average rating if not pre-calculated
            average = obj.reviews.aggregate(Avg('rating'))['rating__avg']
        return round(average, 1) if average is not None else None
        
    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price must be a positive number.")
        return value
    
    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("Stock must be a positive integer.")
        return value
    
    def validate(self, attrs):
        name = attrs.get('name',getattr(self.instance, 'name', None))
        category = attrs.get('category',getattr(self.instance, 'category', None))
        qs= Product.objects.filter(name__iexact=name, category=category)
        if self.instance:
            qs=qs.exclude(pk=self.instance.pk)    ##compare with itself at time of update
        if qs.exists():
            raise serializers.ValidationError("Product with this name already exists in this category.")
        return attrs