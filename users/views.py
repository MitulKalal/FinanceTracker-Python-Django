from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, extend_schema_view

from django.contrib.auth import authenticate

from finance_tracker.schema import ErrorDetailSerializer, LoginRequestSerializer, LoginResponseSerializer
from .models import User
from .serializers import UserSerializer, CreateUserSerializer, UpdateUserSerializer
from .permissions import IsAdminUser


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Auth'],
        summary='Log in and receive JWT tokens',
        request=LoginRequestSerializer,
        responses={
            200: LoginResponseSerializer,
            400: ErrorDetailSerializer,
            401: ErrorDetailSerializer,
        },
    )
    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')

        if not username or not password:
            return Response(
                {'detail': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {'detail': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data,
        })


@extend_schema_view(
    create=extend_schema(
        tags=['Users'],
        summary='Create a new user',
        request=CreateUserSerializer,
        responses={201: UserSerializer, 403: ErrorDetailSerializer},
    ),
)
class RegisterView(generics.CreateAPIView):
    """Admin-only endpoint to create new users."""
    serializer_class = CreateUserSerializer
    permission_classes = [IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    list=extend_schema(
        tags=['Users'],
        summary='List users',
    ),
)
class UserListView(generics.ListAPIView):
    """Admins can see all users."""
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]
    queryset = User.objects.all().order_by('-created_at')


@extend_schema_view(
    retrieve=extend_schema(tags=['Users'], summary='Retrieve a user'),
    update=extend_schema(tags=['Users'], summary='Update a user', request=UpdateUserSerializer),
    partial_update=extend_schema(tags=['Users'], summary='Partially update a user', request=UpdateUserSerializer),
    destroy=extend_schema(
        tags=['Users'],
        summary='Delete a user',
        responses={204: None, 400: ErrorDetailSerializer, 403: ErrorDetailSerializer},
    ),
)
class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    permission_classes = [IsAdminUser]

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return UpdateUserSerializer
        return UserSerializer

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user == request.user:
            return Response(
                {'detail': "You can't delete your own account."},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    retrieve=extend_schema(tags=['Users'], summary='Get the current user'),
    update=extend_schema(tags=['Users'], summary='Update the current user', request=UpdateUserSerializer),
    partial_update=extend_schema(tags=['Users'], summary='Partially update the current user', request=UpdateUserSerializer),
)
class MeView(generics.RetrieveUpdateAPIView):
    """Let users view/update their own profile."""
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return UpdateUserSerializer
        return UserSerializer
