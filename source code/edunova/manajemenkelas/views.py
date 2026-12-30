from django.db.models import ProtectedError
from django.http import FileResponse, Http404
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from . import models, serializers
from .akses import ROLE, AksesSesuaiRole

# kolom yang selalu diisi server dengan user yang login (tidak bisa dipalsukan)
PEMILIK = {
    ('pengumpulan-tugas', 'siswa'): 'id_siswa',
    ('kelas', 'pengajar'): 'id_pengajar',
    ('pengumuman', 'admin'): 'id_user',
    ('pengumuman', 'pengajar'): 'id_user',
    ('diskusi', 'pengajar'): 'id_user',
    ('diskusi', 'siswa'): 'id_user',
    ('komentar-diskusi', 'pengajar'): 'id_user',
    ('komentar-diskusi', 'siswa'): 'id_user',
}


class RoleViewSet(viewsets.ModelViewSet):
    permission_classes = [AksesSesuaiRole]
    resource = ''

    def aturan(self):
        return ROLE[self.request.user.role]

    def get_queryset(self):
        return self.aturan().saring(self.resource, super().get_queryset(), self.request.user)

    def get_serializer(self, *args, **kwargs):
        if 'data' in kwargs:
            data = {k: kwargs['data'][k] for k in kwargs['data']}
            if self.resource == 'kelas' and self.request.user.role == 'pengajar' and 'id_pengajar' in data:
                raise PermissionDenied('Hanya admin yang boleh menentukan dosen pengampu.')
            kolom = PEMILIK.get((self.resource, self.request.user.role))
            if kolom:
                data.pop(kolom, None)
                if self.action == 'create':
                    data[kolom] = self.request.user.pk
                elif self.action == 'update':  # PUT: pertahankan pemilik lama
                    attr = 'pengajar_id' if kolom == 'id_pengajar' else f'{kolom}_id'
                    data[kolom] = getattr(args[0], attr)
            if self.resource == 'pengumpulan-tugas':
                if self.request.user.role == 'siswa':
                    data.pop('nilai', None)
                    data.pop('feedback', None)
                else:  # pengajar hanya boleh memberi nilai
                    data = {k: v for k, v in data.items() if k in ('nilai', 'feedback')}
            kwargs['data'] = data
        return super().get_serializer(*args, **kwargs)

    def cek_tulis(self, serializer):
        if not self.aturan().boleh_tulis(self.resource, serializer.validated_data,
                                         serializer.instance, self.request.user):
            raise PermissionDenied('Data ini di luar kelas/kepemilikan kamu.')

    def perform_create(self, serializer):
        self.cek_tulis(serializer)
        tugas = serializer.validated_data.get('id_tugas')
        if tugas and tugas.deadline and timezone.now() > tugas.deadline:
            raise ValidationError('Deadline tugas sudah lewat.')
        serializer.save()

    def perform_update(self, serializer):
        self.cek_tulis(serializer)
        serializer.save()

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({'detail': 'Tidak bisa dihapus karena masih dipakai oleh kelas.'})

    def kirim_file(self, field):
        f = getattr(self.get_object(), field)
        if not f:
            raise Http404
        return FileResponse(f.open('rb'), as_attachment=True)


class UsersViewSet(RoleViewSet):
    resource = 'pengguna'
    queryset = models.Users.objects.all()
    serializer_class = serializers.UsersSerializer

    def get_queryset(self):
        return models.Users.objects.all()

    @action(detail=False, methods=['get', 'patch'])
    def me(self, request):
        if request.method == 'GET':
            return Response(self.get_serializer(request.user).data)
        data = {k: request.data[k] for k in ('nama', 'email', 'password') if k in request.data}
        s = serializers.UsersSerializer(request.user, data=data, partial=True)
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data)


class MataKuliahViewSet(RoleViewSet):
    resource = 'mata-kuliah'
    queryset = models.MataKuliah.objects.all()
    serializer_class = serializers.MataKuliahSerializer


class KelasViewSet(RoleViewSet):
    resource = 'kelas'
    queryset = models.Kelas.objects.select_related('mata_kuliah', 'pengajar')
    serializer_class = serializers.KelasSerializer

    @action(detail=False, methods=['post'])
    def gabung(self, request):
        kelas = models.Kelas.objects.filter(kode_kelas=request.data.get('kode_kelas')).first()
        if not kelas:
            raise ValidationError({'kode_kelas': 'Kode kelas tidak ditemukan.'})
        e, baru = models.Enrollment.objects.get_or_create(id_kelas=kelas, id_siswa=request.user)
        if not baru and e.status != 'aktif':
            raise PermissionDenied('Keanggotaan kamu dinonaktifkan.')
        return Response(serializers.EnrollmentSerializer(e).data, status=201 if baru else 200)


class EnrollmentViewSet(RoleViewSet):
    resource = 'enrollment'
    queryset = models.Enrollment.objects.select_related('id_kelas', 'id_siswa').order_by('pk')
    serializer_class = serializers.EnrollmentSerializer


class MateriViewSet(RoleViewSet):
    resource = 'materi'
    queryset = models.Materi.objects.select_related('id_kelas')
    serializer_class = serializers.MateriSerializer

    @action(detail=True)
    def unduh(self, request, pk=None):
        return self.kirim_file('file_materi')


class TugasViewSet(RoleViewSet):
    resource = 'tugas'
    queryset = models.Tugas.objects.select_related('id_kelas')
    serializer_class = serializers.TugasSerializer


class PengumpulanTugasViewSet(RoleViewSet):
    resource = 'pengumpulan-tugas'
    queryset = models.PengumpulanTugas.objects.order_by('pk')
    serializer_class = serializers.PengumpulanTugasSerializer

    @action(detail=True)
    def unduh(self, request, pk=None):
        return self.kirim_file('file_jawaban')


class KerjakanMixin:
    """Siswa mengirim {"jawaban": {"<id_soal>": "a"}}, skor dihitung server."""
    hasil_model = None
    fk = ''

    @action(detail=True, methods=['post'])
    def kerjakan(self, request, pk=None):
        obj, now = self.get_object(), timezone.now()
        if (obj.waktu_mulai and now < obj.waktu_mulai) or (obj.waktu_selesai and now > obj.waktu_selesai):
            raise ValidationError('Di luar waktu pengerjaan.')
        jawaban = request.data.get('jawaban')
        if not isinstance(jawaban, dict):
            raise ValidationError({'jawaban': 'Harus berupa objek {id_soal: opsi}.'})
        soal = list(obj.soal.all())
        total = sum(s.bobot for s in soal)
        benar = sum(s.bobot for s in soal
                    if str(jawaban.get(str(s.pk), '')).lower() == s.jawaban_benar.lower())
        skor = round(benar * 100 / total, 2) if total else 0
        hasil, baru = self.hasil_model.objects.get_or_create(
            id_siswa=request.user, **{self.fk: obj},
            defaults={'skor': skor, 'waktu_selesai': now})
        if not baru:
            raise ValidationError('Kamu sudah mengerjakan ini.')
        return Response({'skor': hasil.skor}, status=201)


class KuisViewSet(KerjakanMixin, RoleViewSet):
    resource, fk, hasil_model = 'kuis', 'id_kuis', models.HasilKuis
    queryset = models.Kuis.objects.select_related('id_kelas')
    serializer_class = serializers.KuisSerializer


class SoalKuisViewSet(RoleViewSet):
    resource = 'soal-kuis'
    queryset = models.SoalKuis.objects.order_by('pk')
    serializer_class = serializers.SoalKuisSerializer


class HasilKuisViewSet(RoleViewSet):
    resource = 'hasil-kuis'
    queryset = models.HasilKuis.objects.order_by('pk')
    serializer_class = serializers.HasilKuisSerializer


class UjianViewSet(KerjakanMixin, RoleViewSet):
    resource, fk, hasil_model = 'ujian', 'id_ujian', models.HasilUjian
    queryset = models.Ujian.objects.select_related('id_kelas')
    serializer_class = serializers.UjianSerializer


class SoalUjianViewSet(RoleViewSet):
    resource = 'soal-ujian'
    queryset = models.SoalUjian.objects.order_by('pk')
    serializer_class = serializers.SoalUjianSerializer


class HasilUjianViewSet(RoleViewSet):
    resource = 'hasil-ujian'
    queryset = models.HasilUjian.objects.order_by('pk')
    serializer_class = serializers.HasilUjianSerializer


class NilaiAkhirViewSet(RoleViewSet):
    resource = 'nilai-akhir'
    queryset = models.NilaiAkhir.objects.order_by('pk')
    serializer_class = serializers.NilaiAkhirSerializer

    @action(detail=False, methods=['post'])
    def hitung(self, request):
        kelas = models.Kelas.objects.filter(pk=request.data.get('id_kelas'), pengajar=request.user).first()
        if not kelas:
            raise PermissionDenied('Bukan kelas kamu.')

        def rata(qs, field, jumlah):
            return round(sum(float(getattr(x, field) or 0) for x in qs) / jumlah, 2) if jumlah else 0

        for e in kelas.enrollments.filter(status='aktif'):
            s = e.id_siswa
            t = rata(s.pengumpulan_tugas.filter(id_tugas__id_kelas=kelas), 'nilai', kelas.tugas.count())
            k = rata(s.hasil_kuis.filter(id_kuis__id_kelas=kelas), 'skor', kelas.kuis.count())
            u = rata(s.hasil_ujian.filter(id_ujian__id_kelas=kelas), 'skor', kelas.ujian.count())
            total = round((t + k + u) / 3, 2)
            grade = next((g for batas, g in ((85, 'A'), (70, 'B'), (55, 'C'), (40, 'D')) if total >= batas), 'E')
            models.NilaiAkhir.objects.update_or_create(id_enrollment=e, defaults=dict(
                nilai_tugas=t, nilai_kuis=k, nilai_ujian=u, total=total, grade=grade))
        return Response({'detail': 'Nilai akhir dihitung.'})


class PengumumanViewSet(RoleViewSet):
    resource = 'pengumuman'
    queryset = models.Pengumuman.objects.all()
    serializer_class = serializers.PengumumanSerializer


class DiskusiViewSet(RoleViewSet):
    resource = 'diskusi'
    queryset = models.Diskusi.objects.all()
    serializer_class = serializers.DiskusiSerializer


class KomentarDiskusiViewSet(RoleViewSet):
    resource = 'komentar-diskusi'
    queryset = models.KomentarDiskusi.objects.all()
    serializer_class = serializers.KomentarDiskusiSerializer
