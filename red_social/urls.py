from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r"perfiles", views.PerfilAccesoViewSet)
router.register(r"usuarios", views.UsuarioViewSet)
router.register(r"publicaciones", views.PublicacionViewSet)
router.register(r"interacciones", views.InteraccionViewSet)
router.register(r"auditoria", views.RegistroAuditoriaViewSet)

urlpatterns = [
    # Vista pública de bienvenida
    path("", views.bienvenida, name="bienvenida"),
    # Autenticación por sesiones de Django
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
    # API REST acumulativa
    path("api/", include(router.urls)),
    # CRUD Perfiles de Acceso
    path("perfiles/", views.PerfilAccesoListView.as_view(), name="perfil_lista"),
    path(
        "perfiles/crear/", views.PerfilAccesoCreateView.as_view(), name="perfil_crear"
    ),
    path(
        "perfiles/<int:pk>/",
        views.PerfilAccesoDetailView.as_view(),
        name="perfil_detalle",
    ),
    path(
        "perfiles/<int:pk>/editar/",
        views.PerfilAccesoUpdateView.as_view(),
        name="perfil_editar",
    ),
    path(
        "perfiles/<int:pk>/eliminar/",
        views.PerfilAccesoDeleteView.as_view(),
        name="perfil_eliminar",
    ),
    # CRUD Usuarios
    path("usuarios/", views.UsuarioListView.as_view(), name="usuario_lista"),
    path("usuarios/crear/", views.UsuarioCreateView.as_view(), name="usuario_crear"),
    path(
        "usuarios/<int:pk>/", views.UsuarioDetailView.as_view(), name="usuario_detalle"
    ),
    path(
        "usuarios/<int:pk>/editar/",
        views.UsuarioUpdateView.as_view(),
        name="usuario_editar",
    ),
    path(
        "usuarios/<int:pk>/eliminar/",
        views.UsuarioDeleteView.as_view(),
        name="usuario_eliminar",
    ),
    # CRUD Publicaciones
    path(
        "publicaciones/", views.PublicacionListView.as_view(), name="publicacion_lista"
    ),
    path(
        "publicaciones/crear/",
        views.PublicacionCreateView.as_view(),
        name="publicacion_crear",
    ),
    path(
        "publicaciones/<int:pk>/",
        views.PublicacionDetailView.as_view(),
        name="publicacion_detalle",
    ),
    path(
        "publicaciones/<int:pk>/editar/",
        views.PublicacionUpdateView.as_view(),
        name="publicacion_editar",
    ),
    path(
        "publicaciones/<int:pk>/eliminar/",
        views.PublicacionDeleteView.as_view(),
        name="publicacion_eliminar",
    ),
    # CRUD Interacciones
    path(
        "interacciones/", views.InteraccionListView.as_view(), name="interaccion_lista"
    ),
    path(
        "interacciones/crear/",
        views.InteraccionCreateView.as_view(),
        name="interaccion_crear",
    ),
    path(
        "interacciones/<int:pk>/",
        views.InteraccionDetailView.as_view(),
        name="interaccion_detalle",
    ),
    path(
        "interacciones/<int:pk>/editar/",
        views.InteraccionUpdateView.as_view(),
        name="interaccion_editar",
    ),
    path(
        "interacciones/<int:pk>/eliminar/",
        views.InteraccionDeleteView.as_view(),
        name="interaccion_eliminar",
    ),
    # Consulta Auditoría
    path(
        "auditoria/", views.RegistroAuditoriaListView.as_view(), name="auditoria_lista"
    ),
    path(
        "auditoria/<int:pk>/",
        views.RegistroAuditoriaDetailView.as_view(),
        name="auditoria_detalle",
    ),
]