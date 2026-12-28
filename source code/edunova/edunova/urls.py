from django.urls import include, path
from rest_framework.routers import DefaultRouter
from django.contrib import admin
from manajemenkelas import auth_views, views

router = DefaultRouter()
router.register(r'pengguna', views.UsersViewSet)
router.register(r'mata-kuliah', views.MataKuliahViewSet)
router.register(r'kelas', views.KelasViewSet)
router.register(r'enrollment', views.EnrollmentViewSet)
router.register(r'materi', views.MateriViewSet)
router.register(r'tugas', views.TugasViewSet)
router.register(r'pengumpulan-tugas', views.PengumpulanTugasViewSet)
router.register(r'kuis', views.KuisViewSet)
router.register(r'soal-kuis', views.SoalKuisViewSet)
router.register(r'hasil-kuis', views.HasilKuisViewSet)
router.register(r'ujian', views.UjianViewSet)
router.register(r'soal-ujian', views.SoalUjianViewSet)
router.register(r'hasil-ujian', views.HasilUjianViewSet)
router.register(r'nilai-akhir', views.NilaiAkhirViewSet)
router.register(r'pengumuman', views.PengumumanViewSet)
router.register(r'diskusi', views.DiskusiViewSet)
router.register(r'komentar-diskusi', views.KomentarDiskusiViewSet)

from manajemenkelas import web_login
urlpatterns = [
    path('api-auth/', include(([
        path('login/', web_login.masuk, name='login'),
        path('logout/', web_login.keluar, name='logout'),
    ], 'rest_framework'), namespace='rest_framework')),
    path('api/', include(router.urls)),
    path('api/token/', auth_views.LoginView.as_view(), name='login'),
    path('api/token/refresh/', auth_views.RefreshView.as_view(), name='refresh'),
    path('api/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('admin/', admin.site.urls),
]
