"""Login lewat browser (tombol Log in di /api/), memakai tabel users."""
from django.contrib.auth.hashers import check_password
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from rest_framework.authentication import SessionAuthentication

from .models import Users


class SesiUsers(SessionAuthentication):
    def authenticate(self, request):
        sesi = request._request.session
        user = Users.objects.filter(pk=sesi.get('uid')).first()
        if not user or sesi.get('ver') != user.token_version:
            return None
        self.enforce_csrf(request)
        return (user, None)


def masuk(request):
    pesan = ''
    if request.method == 'POST':
        user = Users.objects.filter(email=request.POST.get('email')).first()
        if user and check_password(request.POST.get('password', ''), user.password):
            request.session.cycle_key()
            request.session['uid'] = user.pk
            request.session['ver'] = user.token_version
            tujuan = request.GET.get('next', '')
            aman = url_has_allowed_host_and_scheme(tujuan, {request.get_host()}, request.is_secure())
            return redirect(tujuan if aman else '/api/')
        pesan = 'Email atau password salah.'
    return render(request, 'masuk.html', {'pesan': pesan})


@require_POST
def keluar(request):
    request.session.flush()
    return redirect('/api/')
