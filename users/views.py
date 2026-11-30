from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, UserRegistrationSerializer

User = get_user_model()


class ManageUserView(generics.RetrieveUpdateAPIView):
    """Endpoint for editing and updating the profile of the in-line process operator"""

    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return self.request.user


class CreateUserView(generics.CreateAPIView):
    """Endpoint for registering a new client"""

    serializer_class = UserRegistrationSerializer
