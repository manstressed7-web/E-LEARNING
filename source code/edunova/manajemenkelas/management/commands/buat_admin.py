from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand

from manajemenkelas.models import Users


class Command(BaseCommand):
    help = 'python manage.py buat_admin email password'

    def add_arguments(self, parser):
        parser.add_argument('email')
        parser.add_argument('password')

    def handle(self, *args, **o):
        Users.objects.update_or_create(email=o['email'], defaults={
            'nama': 'Admin', 'role': 'admin', 'password': make_password(o['password'])})
        self.stdout.write('Admin siap.')
