from django.contrib.auth.models import Group, User
from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from . import models


class UsersSerializer(serializers.ModelSerializer):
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
        else:
            validated_data.pop('password', None)
        return super().update(instance, validated_data)


class MataKuliahSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.MataKuliah
        fields = '__all__'


class KelasSerializer(serializers.ModelSerializer):
    id_mk = serializers.PrimaryKeyRelatedField(source='mata_kuliah', queryset=models.MataKuliah.objects.all(), allow_null=True, required=False)
    id_pengajar = serializers.PrimaryKeyRelatedField(source='pengajar', queryset=models.Users.objects.all())
    class Meta:
        model = models.Kelas
        fields = ['id_kelas', 'id_mk', 'id_pengajar', 'nama_kelas', 'deskripsi', 'kode_kelas', 'created_at']
        read_only_fields = ['created_at']


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Enrollment
        fields = '__all__'
        read_only_fields = ['tanggal_bergabung']


class MateriSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Materi
        fields = '__all__'
        read_only_fields = ['created_at']


class TugasSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Tugas
        fields = '__all__'
        read_only_fields = ['created_at']


class PengumpulanTugasSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.PengumpulanTugas
        fields = '__all__'
        read_only_fields = ['tanggal_kumpul']


class KuisSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Kuis
        fields = '__all__'


class SoalKuisSerializer(serializers.ModelSerializer):
    jawaban_benar = serializers.CharField(write_only=True)
    class Meta:
        model = models.SoalKuis
        fields = '__all__'


class HasilKuisSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.HasilKuis
        fields = '__all__'
        read_only_fields = ['skor']


class UjianSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Ujian
        fields = '__all__'


class SoalUjianSerializer(serializers.ModelSerializer):
    jawaban_benar = serializers.CharField(write_only=True)
    class Meta:
        model = models.SoalUjian
        fields = '__all__'


class HasilUjianSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.HasilUjian
        fields = '__all__'
        read_only_fields = ['skor']


class NilaiAkhirSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.NilaiAkhir
        fields = '__all__'


class PengumumanSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Pengumuman
        fields = '__all__'
        read_only_fields = ['created_at']


class DiskusiSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Diskusi
        fields = '__all__'
        read_only_fields = ['created_at']


class KomentarDiskusiSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.KomentarDiskusi
        fields = '__all__'
        read_only_fields = ['created_at']


class UserSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = ['url', 'username', 'email', 'groups']


class GroupSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Group
        fields = ['url', 'name']
