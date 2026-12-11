from django.contrib.auth.models import Group, User
from rest_framework import permissions, viewsets
from . import models, serializers


class RegisterOrAuthenticated(permissions.BasePermission):
    """Registration is public; the rest of the user API requires a valid token."""
    def has_permission(self, request, view):
        if request.method == 'POST' and view.action == 'create':
            return True
        return bool(request.user and request.user.is_authenticated)


class UsersViewSet(viewsets.ModelViewSet):
    queryset = models.Users.objects.all()
    serializer_class = serializers.UsersSerializer
    permission_classes = [RegisterOrAuthenticated]


class MataKuliahViewSet(viewsets.ModelViewSet):
    queryset = models.MataKuliah.objects.all()
    serializer_class = serializers.MataKuliahSerializer
    permission_classes = [permissions.IsAuthenticated]


class KelasViewSet(viewsets.ModelViewSet):
    queryset = models.Kelas.objects.select_related('mata_kuliah', 'pengajar').all()
    serializer_class = serializers.KelasSerializer
    permission_classes = [permissions.IsAuthenticated]


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = models.Enrollment.objects.select_related('id_kelas', 'id_siswa').all()
    serializer_class = serializers.EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]


class MateriViewSet(viewsets.ModelViewSet):
    queryset = models.Materi.objects.select_related('id_kelas').all()
    serializer_class = serializers.MateriSerializer
    permission_classes = [permissions.IsAuthenticated]


class TugasViewSet(viewsets.ModelViewSet):
    queryset = models.Tugas.objects.select_related('id_kelas').all()
    serializer_class = serializers.TugasSerializer
    permission_classes = [permissions.IsAuthenticated]


class PengumpulanTugasViewSet(viewsets.ModelViewSet):
    queryset = models.PengumpulanTugas.objects.select_related('id_tugas', 'id_siswa').all()
    serializer_class = serializers.PengumpulanTugasSerializer
    permission_classes = [permissions.IsAuthenticated]


class KuisViewSet(viewsets.ModelViewSet):
    queryset = models.Kuis.objects.select_related('id_kelas').all()
    serializer_class = serializers.KuisSerializer
    permission_classes = [permissions.IsAuthenticated]


class SoalKuisViewSet(viewsets.ModelViewSet):
    queryset = models.SoalKuis.objects.select_related('id_kuis').all()
    serializer_class = serializers.SoalKuisSerializer
    permission_classes = [permissions.IsAuthenticated]


class HasilKuisViewSet(viewsets.ModelViewSet):
    queryset = models.HasilKuis.objects.select_related('id_kuis', 'id_siswa').all()
    serializer_class = serializers.HasilKuisSerializer
    permission_classes = [permissions.IsAuthenticated]


class UjianViewSet(viewsets.ModelViewSet):
    queryset = models.Ujian.objects.select_related('id_kelas').all()
    serializer_class = serializers.UjianSerializer
    permission_classes = [permissions.IsAuthenticated]


class SoalUjianViewSet(viewsets.ModelViewSet):
    queryset = models.SoalUjian.objects.select_related('id_ujian').all()
    serializer_class = serializers.SoalUjianSerializer
    permission_classes = [permissions.IsAuthenticated]


class HasilUjianViewSet(viewsets.ModelViewSet):
    queryset = models.HasilUjian.objects.select_related('id_ujian', 'id_siswa').all()
    serializer_class = serializers.HasilUjianSerializer
    permission_classes = [permissions.IsAuthenticated]


class NilaiAkhirViewSet(viewsets.ModelViewSet):
    queryset = models.NilaiAkhir.objects.select_related('id_enrollment').all()
    serializer_class = serializers.NilaiAkhirSerializer
    permission_classes = [permissions.IsAuthenticated]


class PengumumanViewSet(viewsets.ModelViewSet):
    queryset = models.Pengumuman.objects.select_related('id_kelas', 'id_user').all()
    serializer_class = serializers.PengumumanSerializer
    permission_classes = [permissions.IsAuthenticated]


class DiskusiViewSet(viewsets.ModelViewSet):
    queryset = models.Diskusi.objects.select_related('id_kelas', 'id_user').all()
    serializer_class = serializers.DiskusiSerializer
    permission_classes = [permissions.IsAuthenticated]


class KomentarDiskusiViewSet(viewsets.ModelViewSet):
    queryset = models.KomentarDiskusi.objects.select_related('id_diskusi', 'id_user').all()
    serializer_class = serializers.KomentarDiskusiSerializer
    permission_classes = [permissions.IsAuthenticated]


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = serializers.UserSerializer
    permission_classes = [permissions.IsAuthenticated]


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all().order_by('name')
    serializer_class = serializers.GroupSerializer
    permission_classes = [permissions.IsAuthenticated]
