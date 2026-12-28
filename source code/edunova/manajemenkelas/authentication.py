"""AUTENTIKASI: siapa yang sedang login (tabel `users`, bukan auth.User bawaan Django)."""
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Users


def user_dari_token(token):
    user = Users.objects.filter(pk=token.get('id_user')).first()
    # token_version naik saat logout / ganti password, jadi token lama ditolak
    if not user or token.get('ver') != user.token_version:
        raise AuthenticationFailed('Token tidak berlaku, silakan login lagi.')
    return user


class UsersJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        return user_dari_token(validated_token)
