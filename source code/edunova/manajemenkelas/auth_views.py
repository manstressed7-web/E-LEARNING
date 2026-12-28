"""Endpoint login, refresh token, dan logout."""
from django.contrib.auth.hashers import check_password
from rest_framework import permissions, serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .authentication import user_dari_token
from .models import Users


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class Publik(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get_authenticate_header(self, request):
        return 'Bearer'


class LoginView(Publik):
    def post(self, request):
        s = LoginSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = Users.objects.filter(email=s.validated_data['email']).first()
        if not user or not check_password(s.validated_data['password'], user.password):
            raise AuthenticationFailed('Email atau password salah.')
        refresh = RefreshToken()
        refresh['id_user'] = user.pk
        refresh['ver'] = user.token_version
        refresh['role'] = user.role
        return Response({'access': str(refresh.access_token), 'refresh': str(refresh),
                         'user': {'id_user': user.pk, 'nama': user.nama, 'role': user.role}})


class RefreshView(Publik):
    def post(self, request):
        try:
            refresh = RefreshToken(request.data.get('refresh', ''))
        except TokenError:
            raise AuthenticationFailed('Refresh token tidak valid.')
        user_dari_token(refresh)
        return Response({'access': str(refresh.access_token)})


class LogoutView(APIView):
    def post(self, request):
        request.user.token_version += 1
        request.user.save(update_fields=['token_version'])
        return Response(status=204)
