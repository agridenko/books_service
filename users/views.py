from django.contrib.auth import get_user_model
from rest_framework import generics, permissions

from users.serializers import UserRegistrationSerializer, UserSerializer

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
