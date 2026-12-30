from django.utils.crypto import get_random_string
from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from . import models


class Dasar(serializers.ModelSerializer):
    """Menambahkan label (nama) supaya app tidak hanya menerima ID."""
    def to_representation(self, o):
        d = super().to_representation(o)
        if isinstance(o, models.Kelas):
            d.update(nama_pengajar=o.pengajar.nama, nama_mk=o.mata_kuliah.nama_mk if o.mata_kuliah else '',
                     jumlah_peserta=o.enrollments.filter(status='aktif').count())
        for f in ('id_siswa', 'id_user'):
            u = getattr(o, f, None)
            if isinstance(u, models.Users) and u is not o:
                d['nama_user'] = u.nama
        if isinstance(o, models.NilaiAkhir):
            d.update(nama_user=o.id_enrollment.id_siswa.nama, id_kelas=o.id_enrollment.id_kelas_id,
                     nama_kelas=o.id_enrollment.id_kelas.nama_kelas)
        if isinstance(o, models.Diskusi):
            d['jumlah_komentar'] = o.komentar.count()
        req = self.context.get('request')
        if isinstance(o, (models.SoalKuis, models.SoalUjian)) and req and getattr(req.user, 'role', '') == 'pengajar':
            d['jawaban_benar'] = o.jawaban_benar
        return d


class UsersSerializer(Dasar):
    class Meta:
        model = models.Users
        fields = ['id_user', 'nama', 'email', 'password', 'role', 'created_at']
        read_only_fields = ['id_user', 'created_at']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if validated_data.get('password'):
            validated_data['password'] = make_password(validated_data['password'])
            instance.token_version += 1
        else:
            validated_data.pop('password', None)
        return super().update(instance, validated_data)


class MataKuliahSerializer(Dasar):
    class Meta:
        model = models.MataKuliah
        fields = '__all__'


class KelasSerializer(Dasar):
    id_mk = serializers.PrimaryKeyRelatedField(source='mata_kuliah', queryset=models.MataKuliah.objects.all(), allow_null=True, required=False)
    id_pengajar = serializers.PrimaryKeyRelatedField(source='pengajar', queryset=models.Users.objects.filter(role='pengajar'),
        error_messages={'does_not_exist': 'Dosen pengampu harus user dengan role pengajar.'})
    class Meta:
        model = models.Kelas
        fields = ['id_kelas', 'id_mk', 'id_pengajar', 'nama_kelas', 'deskripsi', 'kode_kelas', 'created_at']
        read_only_fields = ['created_at']
        extra_kwargs = {'kode_kelas': {'required': False}}

    def create(self, data):
        data.setdefault('kode_kelas', get_random_string(6).upper())
        return super().create(data)


class EnrollmentSerializer(Dasar):
    class Meta:
        model = models.Enrollment
        fields = '__all__'
        read_only_fields = ['tanggal_bergabung']


class MateriSerializer(Dasar):
    class Meta:
        model = models.Materi
        fields = '__all__'
        read_only_fields = ['created_at']


class TugasSerializer(Dasar):
    class Meta:
        model = models.Tugas
        fields = '__all__'
        read_only_fields = ['created_at']


class PengumpulanTugasSerializer(Dasar):
    class Meta:
        model = models.PengumpulanTugas
        fields = '__all__'
        read_only_fields = ['tanggal_kumpul']


class KuisSerializer(Dasar):
    class Meta:
        model = models.Kuis
        fields = '__all__'


class SoalKuisSerializer(Dasar):
    jawaban_benar = serializers.CharField(write_only=True)
    class Meta:
        model = models.SoalKuis
        fields = '__all__'


class HasilKuisSerializer(Dasar):
    class Meta:
        model = models.HasilKuis
        fields = '__all__'
        read_only_fields = ['skor']


class UjianSerializer(Dasar):
    class Meta:
        model = models.Ujian
        fields = '__all__'


class SoalUjianSerializer(Dasar):
    jawaban_benar = serializers.CharField(write_only=True)
    class Meta:
        model = models.SoalUjian
        fields = '__all__'


class HasilUjianSerializer(Dasar):
    class Meta:
        model = models.HasilUjian
        fields = '__all__'
        read_only_fields = ['skor']


class NilaiAkhirSerializer(Dasar):
    class Meta:
        model = models.NilaiAkhir
        fields = '__all__'


class PengumumanSerializer(Dasar):
    class Meta:
        model = models.Pengumuman
        fields = '__all__'
        read_only_fields = ['created_at']


class DiskusiSerializer(Dasar):
    class Meta:
        model = models.Diskusi
        fields = '__all__'
        read_only_fields = ['created_at']


class KomentarDiskusiSerializer(Dasar):
    class Meta:
        model = models.KomentarDiskusi
        fields = '__all__'
        read_only_fields = ['created_at']
