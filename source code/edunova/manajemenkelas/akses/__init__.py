"""AUTORISASI: pilih aturan sesuai role. Aturan tiap aktor ada di file terpisah."""
from rest_framework import permissions

from . import admin, pengajar, siswa

ROLE = {'admin': admin, 'pengajar': pengajar, 'siswa': siswa}


class AksesSesuaiRole(permissions.BasePermission):
    message = 'Role kamu tidak punya akses untuk aksi ini.'

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if view.action == 'me':  # Mengelola Profil: semua role
            return True
        aturan = ROLE.get(request.user.role)
        # action None = method tidak tersedia, biarkan DRF membalas 405
        return aturan is not None and (view.action is None or view.action in aturan.IZIN.get(view.resource, ()))
