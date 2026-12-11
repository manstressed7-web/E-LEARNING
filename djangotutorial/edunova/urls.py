from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib import admin
from manajemenkelas import views

router = DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'groups', views.GroupViewSet)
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

urlpatterns = [
    path('', include(router.urls)),
    # JWT endpoints dipertahankan seperti konfigurasi sebelumnya.
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
]
