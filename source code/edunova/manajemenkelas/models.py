from django.db import models


class Users(models.Model):
    ROLE_CHOICES = [('admin', 'Admin'), ('pengajar', 'Pengajar'), ('siswa', 'Siswa')]
    id_user = models.AutoField(primary_key=True)
    nama = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, unique=True)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    token_version = models.PositiveIntegerField(default=0, editable=False)

    is_authenticated = True  # dipakai DRF untuk user yang sudah login

    class Meta:
        db_table = 'users'
        ordering = ['-created_at']

    def __str__(self):
        return self.nama


class MataKuliah(models.Model):
    id_mk = models.AutoField(primary_key=True)
    kode_mk = models.CharField(max_length=30, unique=True)
    nama_mk = models.CharField(max_length=150)
    sks = models.PositiveSmallIntegerField()
    deskripsi = models.TextField(blank=True)

    class Meta:
        db_table = 'mata_kuliah'
        ordering = ['nama_mk']

    def __str__(self):
        return self.nama_mk


class Kelas(models.Model):
    id_kelas = models.AutoField(primary_key=True)
    mata_kuliah = models.ForeignKey(MataKuliah, on_delete=models.PROTECT, db_column='id_mk', related_name='kelas', null=True, blank=True)
    pengajar = models.ForeignKey(Users, on_delete=models.PROTECT, db_column='id_pengajar', related_name='kelas_diampu')
    nama_kelas = models.CharField(max_length=100)
    deskripsi = models.TextField(blank=True)
    kode_kelas = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'kelas'
        ordering = ['-created_at']

    def __str__(self):
        return self.nama_kelas


class Enrollment(models.Model):
    STATUS_CHOICES = [('aktif', 'Aktif'), ('nonaktif', 'Nonaktif')]
    id_enrollment = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(Kelas, on_delete=models.CASCADE, db_column='id_kelas', related_name='enrollments')
    id_siswa = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='id_siswa', related_name='enrollments')
    tanggal_bergabung = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='aktif')

    class Meta:
        db_table = 'enrollment'
        constraints = [models.UniqueConstraint(fields=['id_kelas', 'id_siswa'], name='uniq_siswa_per_kelas')]


class Materi(models.Model):
    id_materi = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(Kelas, on_delete=models.CASCADE, db_column='id_kelas', related_name='materi')
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True)
    file_materi = models.FileField(upload_to='materi/', blank=True, null=True)
    tipe = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'materi'
        ordering = ['-created_at']


class Tugas(models.Model):
    id_tugas = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(Kelas, on_delete=models.CASCADE, db_column='id_kelas', related_name='tugas')
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True)
    deadline = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tugas'
        ordering = ['-created_at']


class PengumpulanTugas(models.Model):
    id_pengumpulan = models.AutoField(primary_key=True)
    id_tugas = models.ForeignKey(Tugas, on_delete=models.CASCADE, db_column='id_tugas', related_name='pengumpulan')
    id_siswa = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='id_siswa', related_name='pengumpulan_tugas')
    file_jawaban = models.FileField(upload_to='jawaban_tugas/', blank=True, null=True)
    tanggal_kumpul = models.DateTimeField(auto_now_add=True)
    nilai = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)

    class Meta:
        db_table = 'pengumpulan_tugas'
        constraints = [models.UniqueConstraint(fields=['id_tugas', 'id_siswa'], name='uniq_pengumpulan_siswa_tugas')]


class Kuis(models.Model):
    id_kuis = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(Kelas, on_delete=models.CASCADE, db_column='id_kelas', related_name='kuis')
    judul = models.CharField(max_length=200)
    durasi_menit = models.PositiveIntegerField(default=30)
    waktu_mulai = models.DateTimeField(null=True, blank=True)
    waktu_selesai = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'kuis'
        ordering = ['-id_kuis']


class SoalKuis(models.Model):
    id_soal = models.AutoField(primary_key=True)
    id_kuis = models.ForeignKey(Kuis, on_delete=models.CASCADE, db_column='id_kuis', related_name='soal')
    pertanyaan = models.TextField()
    opsi_a = models.CharField(max_length=500)
    opsi_b = models.CharField(max_length=500)
    opsi_c = models.CharField(max_length=500, blank=True)
    opsi_d = models.CharField(max_length=500, blank=True)
    jawaban_benar = models.CharField(max_length=1)
    bobot = models.PositiveSmallIntegerField(default=1)

    class Meta:
        db_table = 'soal_kuis'


class HasilKuis(models.Model):
    id_hasil = models.AutoField(primary_key=True)
    id_kuis = models.ForeignKey(Kuis, on_delete=models.CASCADE, db_column='id_kuis', related_name='hasil')
    id_siswa = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='id_siswa', related_name='hasil_kuis')
    skor = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    waktu_mulai = models.DateTimeField(null=True, blank=True)
    waktu_selesai = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'hasil_kuis'
        constraints = [models.UniqueConstraint(fields=['id_kuis', 'id_siswa'], name='uniq_hasil_kuis_siswa')]


class Ujian(models.Model):
    JENIS_CHOICES = [('UTS', 'UTS'), ('UAS', 'UAS')]
    id_ujian = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(Kelas, on_delete=models.CASCADE, db_column='id_kelas', related_name='ujian')
    judul = models.CharField(max_length=200)
    jenis = models.CharField(max_length=10, choices=JENIS_CHOICES)
    durasi_menit = models.PositiveIntegerField(default=60)
    waktu_mulai = models.DateTimeField(null=True, blank=True)
    waktu_selesai = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'ujian'
        ordering = ['-id_ujian']


class SoalUjian(models.Model):
    id_soal_ujian = models.AutoField(primary_key=True)
    id_ujian = models.ForeignKey(Ujian, on_delete=models.CASCADE, db_column='id_ujian', related_name='soal')
    pertanyaan = models.TextField()
    opsi_a = models.CharField(max_length=500)
    opsi_b = models.CharField(max_length=500)
    opsi_c = models.CharField(max_length=500, blank=True)
    opsi_d = models.CharField(max_length=500, blank=True)
    jawaban_benar = models.CharField(max_length=1)
    bobot = models.PositiveSmallIntegerField(default=1)

    class Meta:
        db_table = 'soal_ujian'


class HasilUjian(models.Model):
    id_hasil_ujian = models.AutoField(primary_key=True)
    id_ujian = models.ForeignKey(Ujian, on_delete=models.CASCADE, db_column='id_ujian', related_name='hasil')
    id_siswa = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='id_siswa', related_name='hasil_ujian')
    skor = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    waktu_mulai = models.DateTimeField(null=True, blank=True)
    waktu_selesai = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'hasil_ujian'
        constraints = [models.UniqueConstraint(fields=['id_ujian', 'id_siswa'], name='uniq_hasil_ujian_siswa')]


class NilaiAkhir(models.Model):
    id_nilai = models.AutoField(primary_key=True)
    id_enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, db_column='id_enrollment', related_name='nilai_akhir')
    nilai_tugas = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    nilai_kuis = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    nilai_ujian = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    grade = models.CharField(max_length=2, blank=True)

    class Meta:
        db_table = 'nilai_akhir'


class Pengumuman(models.Model):
    id_pengumuman = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(Kelas, on_delete=models.CASCADE, db_column='id_kelas', related_name='pengumuman', null=True, blank=True)
    id_user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='id_user', related_name='pengumuman')
    judul = models.CharField(max_length=200)
    isi = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'pengumuman'
        ordering = ['-created_at']


class Diskusi(models.Model):
    id_diskusi = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(Kelas, on_delete=models.CASCADE, db_column='id_kelas', related_name='diskusi')
    id_user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='id_user', related_name='diskusi')
    judul = models.CharField(max_length=200)
    isi = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'diskusi'
        ordering = ['-created_at']


class KomentarDiskusi(models.Model):
    id_komentar = models.AutoField(primary_key=True)
    id_diskusi = models.ForeignKey(Diskusi, on_delete=models.CASCADE, db_column='id_diskusi', related_name='komentar')
    id_user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='id_user', related_name='komentar_diskusi')
    isi = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'komentar_diskusi'
        ordering = ['created_at']
