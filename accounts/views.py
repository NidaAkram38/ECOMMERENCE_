# from rest_framework import permissions, generics, status
# from django.contrib.auth import get_user_model
# from .serializers import UserSerializer, RegisterSerializer

# User = get_user_model()

# class RegisterView(generics.CreateAPIView):   ##access by anyone
#     queryset = User.objects.all()
#     serializer_class = RegisterSerializer
#     permission_classes = [permissions.AllowAny]

# class MyView(generics.RetrieveAPIView):       ##access by authenticated users
#     serializer_class = UserSerializer
#     permission_classes = [permissions.IsAuthenticated]
    
#     def get_object(self):
#         return self.request.user




from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, RegisterSerializer

User = get_user_model()

class RegisterView(APIView):   ##access by anyone without login
    
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        try:
            serializer = RegisterSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user = serializer.save()
            return Response({
                "message": "User registered successfully.",
                "data": UserSerializer(user).data
                }, 
                status=status.HTTP_201_CREATED
                            )
        
        except Exception as e:
            return Response(
                {"message": "Something went wrong while registering user.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    # def get(self, request):
    #     return Response({"message": "GET is not allowed."}, status=status.HTTP_200_OK)

class MyView(APIView):       ##access by authenticated users
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        try:
            serializer = UserSerializer(request.user)
            return Response({
                "message": "Your profile", 
                "data": serializer.data},
                status=status.HTTP_200_OK
                )
        except Exception as e:
            return Response(
                {"message": "Something went wrong while fetching user profile.", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    # def post(self, request):
    #     return Response({"message": "POST is not allowed here."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    # def put(self, request):
    #     return Response({"message": "PUT is not allowed here."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    # def delete(self, request):
    #     return Response({"message": "DELETE is not allowed here."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    # def patch(self, request):
    #     return Response({"message": "PATCH is not allowed here."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
   