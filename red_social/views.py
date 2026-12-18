from django.shortcuts import render
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema

from .models import PerfilAcceso, Usuario, Publicacion, Interaccion, RegistroAuditoria
from .serializers import (
    PerfilAccesoSerializer,
    UsuarioSerializer,
    PublicacionSerializer,
    InteraccionSerializer,
    RegistroAuditoriaSerializer,
)
from .forms import (
    PerfilAccesoForm,
    UsuarioForm,
    PublicacionForm,
    InteraccionForm,
)


# ==========================================
# MIXIN Y CLASE DE PERMISOS REUTILIZABLES
# ==========================================
class AccesoDenegadoMixin:
    """
    Diferencia entre usuario no autenticado (redirige a /login/) y usuario
    autenticado sin permisos suficientes (devuelve HTTP 403 con 403.html).
    """

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied(
                self.get_permission_denied_message()
                or "No tienes los permisos necesarios para acceder o ejecutar esta acción."
            )
        return redirect_to_login(
            self.request.get_full_path(),
            self.get_login_url(),
            self.get_redirect_field_name(),
        )


class PermisosModeloCRUD(permissions.DjangoModelPermissions):
    """
    Extiende DjangoModelPermissions para exigir también el permiso view_<modelo>
    en peticiones GET y HEAD de la API REST.
    """

    perms_map = {
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": [],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "POST": ["%(app_label)s.add_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
        "DELETE": ["%(app_label)s.delete_%(model_name)s"],
    }


# ==========================================
# VISTA PÚBLICA DE BIENVENIDA
# ==========================================
def bienvenida(request):
    contexto = {
        "total_perfiles": PerfilAcceso.objects.count(),
        "total_usuarios": Usuario.objects.count(),
        "total_publicaciones": Publicacion.objects.count(),
        "total_interacciones": Interaccion.objects.count(),
        "total_auditoria": RegistroAuditoria.objects.count(),
    }
    return render(request, "bienvenida.html", contexto)


# ==========================================
# API REST (VIEWSETS PROTEGIDOS Y DOCUMENTADOS)
# ==========================================
class PerfilAccesoViewSet(viewsets.ModelViewSet):
    """Gestiona perfiles de acceso del sistema (Administrador, Moderador, Usuario Base)."""

    queryset = PerfilAcceso.objects.all()
    serializer_class = PerfilAccesoSerializer
    permission_classes = [PermisosModeloCRUD]


class UsuarioViewSet(viewsets.ModelViewSet):
    """Administra las cuentas de usuario de negocio de la red social."""

    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [PermisosModeloCRUD]


class PublicacionViewSet(viewsets.ModelViewSet):
    """Gestiona publicaciones habilitadas; DELETE archiva y audita el registro."""

    queryset = Publicacion.objects.filter(habilitado=True)
    serializer_class = PublicacionSerializer
    permission_classes = [PermisosModeloCRUD]

    @swagger_auto_schema(
        operation_summary="Archivar publicación (borrado lógico)",
        operation_description=(
            "Cambia el estado de la publicación a 'Archivada', desactiva "
            "'habilitado' y genera un registro automático en RegistroAuditoria."
        ),
        responses={
            200: "Publicación archivada y auditada correctamente.",
            403: "Permisos insuficientes o usuario no autenticado.",
        },
    )
    def destroy(self, request, *args, **kwargs):
        publicacion = self.get_object()

        publicacion.estado = "Archivada"
        publicacion.habilitado = False
        publicacion.save()

        RegistroAuditoria.objects.create(
            usuario_responsable=publicacion.autor,
            accion_realizada="Publicación Archivada/Eliminada por API",
            tabla_afectada="Publicacion",
            id_registro_afectado=publicacion.id,
            detalle=(
                f"La publicación '{publicacion.contenido[:20]}...' fue archivada "
                f"(sesión: {request.user.username})."
            ),
        )

        return Response(
            {"mensaje": "Publicación archivada y auditada correctamente."},
            status=status.HTTP_200_OK,
        )


class InteraccionViewSet(viewsets.ModelViewSet):
    """Administra Likes, Comentarios y Compartidos sobre publicaciones."""

    queryset = Interaccion.objects.all()
    serializer_class = InteraccionSerializer
    permission_classes = [PermisosModeloCRUD]


class RegistroAuditoriaViewSet(viewsets.ModelViewSet):
    """Consulta y gestión de la bitácora de auditoría del sistema."""

    queryset = RegistroAuditoria.objects.all()
    serializer_class = RegistroAuditoriaSerializer
    permission_classes = [PermisosModeloCRUD]


# ==========================================
# CRUD WEB - PERFILES DE ACCESO
# ==========================================
class PerfilAccesoListView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, ListView
):
    model = PerfilAcceso
    template_name = "red_social/perfiles/lista.html"
    context_object_name = "perfiles"
    ordering = ["id"]
    permission_required = "red_social.view_perfilacceso"


class PerfilAccesoDetailView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DetailView
):
    model = PerfilAcceso
    template_name = "red_social/perfiles/detalle.html"
    context_object_name = "perfil"
    permission_required = "red_social.view_perfilacceso"


class PerfilAccesoCreateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, CreateView
):
    model = PerfilAcceso
    form_class = PerfilAccesoForm
    template_name = "red_social/perfiles/formulario.html"
    success_url = reverse_lazy("perfil_lista")
    permission_required = "red_social.add_perfilacceso"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Nuevo Perfil de Acceso"
        context["boton_texto"] = "Guardar Perfil"
        context["cancel_url"] = reverse_lazy("perfil_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=None,
            accion_realizada="Creación por Web",
            tabla_afectada="PerfilAcceso",
            id_registro_afectado=self.object.id,
            detalle=(
                f"Se creó el perfil '{self.object.nombre}' "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Perfil de acceso creado correctamente.")
        return response


class PerfilAccesoUpdateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, UpdateView
):
    model = PerfilAcceso
    form_class = PerfilAccesoForm
    template_name = "red_social/perfiles/formulario.html"
    success_url = reverse_lazy("perfil_lista")
    permission_required = "red_social.change_perfilacceso"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = f"Editar Perfil: {self.object.nombre}"
        context["boton_texto"] = "Actualizar Perfil"
        context["cancel_url"] = reverse_lazy("perfil_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=None,
            accion_realizada="Actualización por Web",
            tabla_afectada="PerfilAcceso",
            id_registro_afectado=self.object.id,
            detalle=(
                f"Se actualizó el perfil '{self.object.nombre}' "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Perfil de acceso actualizado correctamente.")
        return response


class PerfilAccesoDeleteView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DeleteView
):
    model = PerfilAcceso
    template_name = "red_social/perfiles/confirmar_eliminar.html"
    context_object_name = "perfil"
    success_url = reverse_lazy("perfil_lista")
    permission_required = "red_social.delete_perfilacceso"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse_lazy("perfil_lista")
        return context

    def form_valid(self, form):
        obj_id = self.object.id
        obj_nombre = str(self.object)
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=None,
            accion_realizada="Eliminación por Web",
            tabla_afectada="PerfilAcceso",
            id_registro_afectado=obj_id,
            detalle=(
                f"Se eliminó el perfil '{obj_nombre}' "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Perfil de acceso eliminado correctamente.")
        return response


# ==========================================
# CRUD WEB - USUARIOS
# ==========================================
class UsuarioListView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, ListView
):
    model = Usuario
    template_name = "red_social/usuarios/lista.html"
    context_object_name = "usuarios"
    ordering = ["-created_at"]
    permission_required = "red_social.view_usuario"


class UsuarioDetailView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DetailView
):
    model = Usuario
    template_name = "red_social/usuarios/detalle.html"
    context_object_name = "usuario"
    permission_required = "red_social.view_usuario"


class UsuarioCreateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, CreateView
):
    model = Usuario
    form_class = UsuarioForm
    template_name = "red_social/usuarios/formulario.html"
    success_url = reverse_lazy("usuario_lista")
    permission_required = "red_social.add_usuario"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Registrar Nuevo Usuario"
        context["boton_texto"] = "Registrar Usuario"
        context["cancel_url"] = reverse_lazy("usuario_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=self.object,
            accion_realizada="Creación por Web",
            tabla_afectada="Usuario",
            id_registro_afectado=self.object.id,
            detalle=(
                f"Se registró el usuario '{self.object.nombre}' ({self.object.rut}) "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Usuario registrado correctamente.")
        return response


class UsuarioUpdateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, UpdateView
):
    model = Usuario
    form_class = UsuarioForm
    template_name = "red_social/usuarios/formulario.html"
    success_url = reverse_lazy("usuario_lista")
    permission_required = "red_social.change_usuario"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = f"Editar Usuario: {self.object.nombre}"
        context["boton_texto"] = "Actualizar Usuario"
        context["cancel_url"] = reverse_lazy("usuario_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=self.object,
            accion_realizada="Actualización por Web",
            tabla_afectada="Usuario",
            id_registro_afectado=self.object.id,
            detalle=(
                f"Se actualizaron los datos de '{self.object.nombre}' "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Usuario actualizado correctamente.")
        return response


class UsuarioDeleteView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DeleteView
):
    model = Usuario
    template_name = "red_social/usuarios/confirmar_eliminar.html"
    context_object_name = "usuario"
    success_url = reverse_lazy("usuario_lista")
    permission_required = "red_social.delete_usuario"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse_lazy("usuario_lista")
        return context

    def form_valid(self, form):
        obj_id = self.object.id
        obj_nombre = str(self.object)
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=None,
            accion_realizada="Eliminación por Web",
            tabla_afectada="Usuario",
            id_registro_afectado=obj_id,
            detalle=(
                f"Se eliminó el usuario '{obj_nombre}' "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Usuario eliminado correctamente.")
        return response


# ==========================================
# CRUD WEB - PUBLICACIONES
# ==========================================
class PublicacionListView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, ListView
):
    model = Publicacion
    template_name = "red_social/publicaciones/lista.html"
    context_object_name = "publicaciones"
    ordering = ["-created_at"]
    permission_required = "red_social.view_publicacion"


class PublicacionDetailView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DetailView
):
    model = Publicacion
    template_name = "red_social/publicaciones/detalle.html"
    context_object_name = "publicacion"
    permission_required = "red_social.view_publicacion"


class PublicacionCreateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, CreateView
):
    model = Publicacion
    form_class = PublicacionForm
    template_name = "red_social/publicaciones/formulario.html"
    success_url = reverse_lazy("publicacion_lista")
    permission_required = "red_social.add_publicacion"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Nueva Publicación"
        context["boton_texto"] = "Publicar"
        context["cancel_url"] = reverse_lazy("publicacion_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=self.object.autor,
            accion_realizada="Creación por Web",
            tabla_afectada="Publicacion",
            id_registro_afectado=self.object.id,
            detalle=(
                f"Nueva publicación de {self.object.autor.nombre} "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Publicación creada correctamente.")
        return response


class PublicacionUpdateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, UpdateView
):
    model = Publicacion
    form_class = PublicacionForm
    template_name = "red_social/publicaciones/formulario.html"
    success_url = reverse_lazy("publicacion_lista")
    permission_required = "red_social.change_publicacion"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = f"Editar Publicación #{self.object.id}"
        context["boton_texto"] = "Actualizar Publicación"
        context["cancel_url"] = reverse_lazy("publicacion_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=self.object.autor,
            accion_realizada="Actualización por Web",
            tabla_afectada="Publicacion",
            id_registro_afectado=self.object.id,
            detalle=(
                f"Publicación #{self.object.id} modificada "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Publicación actualizada correctamente.")
        return response


class PublicacionDeleteView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DeleteView
):
    model = Publicacion
    template_name = "red_social/publicaciones/confirmar_eliminar.html"
    context_object_name = "publicacion"
    success_url = reverse_lazy("publicacion_lista")
    permission_required = "red_social.delete_publicacion"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse_lazy("publicacion_lista")
        return context

    def form_valid(self, form):
        obj_id = self.object.id
        autor = self.object.autor
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=autor,
            accion_realizada="Eliminación por Web",
            tabla_afectada="Publicacion",
            id_registro_afectado=obj_id,
            detalle=(
                f"Se eliminó la publicación #{obj_id} "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Publicación eliminada correctamente.")
        return response


# ==========================================
# CRUD WEB - INTERACCIONES
# ==========================================
class InteraccionListView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, ListView
):
    model = Interaccion
    template_name = "red_social/interacciones/lista.html"
    context_object_name = "interacciones"
    ordering = ["-created_at"]
    permission_required = "red_social.view_interaccion"


class InteraccionDetailView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DetailView
):
    model = Interaccion
    template_name = "red_social/interacciones/detalle.html"
    context_object_name = "interaccion"
    permission_required = "red_social.view_interaccion"


class InteraccionCreateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, CreateView
):
    model = Interaccion
    form_class = InteraccionForm
    template_name = "red_social/interacciones/formulario.html"
    success_url = reverse_lazy("interaccion_lista")
    permission_required = "red_social.add_interaccion"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Registrar Interacción"
        context["boton_texto"] = "Guardar Interacción"
        context["cancel_url"] = reverse_lazy("interaccion_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=self.object.usuario,
            accion_realizada="Creación por Web",
            tabla_afectada="Interaccion",
            id_registro_afectado=self.object.id,
            detalle=(
                f"{self.object.tipo_interaccion} en Publicación #{self.object.publicacion.id} "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Interacción registrada correctamente.")
        return response


class InteraccionUpdateView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, UpdateView
):
    model = Interaccion
    form_class = InteraccionForm
    template_name = "red_social/interacciones/formulario.html"
    success_url = reverse_lazy("interaccion_lista")
    permission_required = "red_social.change_interaccion"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = f"Editar Interacción #{self.object.id}"
        context["boton_texto"] = "Actualizar Interacción"
        context["cancel_url"] = reverse_lazy("interaccion_lista")
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=self.object.usuario,
            accion_realizada="Actualización por Web",
            tabla_afectada="Interaccion",
            id_registro_afectado=self.object.id,
            detalle=(
                f"Interacción #{self.object.id} modificada "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Interacción actualizada correctamente.")
        return response


class InteraccionDeleteView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DeleteView
):
    model = Interaccion
    template_name = "red_social/interacciones/confirmar_eliminar.html"
    context_object_name = "interaccion"
    success_url = reverse_lazy("interaccion_lista")
    permission_required = "red_social.delete_interaccion"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse_lazy("interaccion_lista")
        return context

    def form_valid(self, form):
        obj_id = self.object.id
        usuario = self.object.usuario
        response = super().form_valid(form)
        RegistroAuditoria.objects.create(
            usuario_responsable=usuario,
            accion_realizada="Eliminación por Web",
            tabla_afectada="Interaccion",
            id_registro_afectado=obj_id,
            detalle=(
                f"Se eliminó la interacción #{obj_id} "
                f"(sesión: {self.request.user.username})."
            ),
        )
        messages.success(self.request, "Interacción eliminada correctamente.")
        return response


# ==========================================
# CONSULTA WEB - AUDITORÍA (SOLO LECTURA)
# ==========================================
class RegistroAuditoriaListView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, ListView
):
    model = RegistroAuditoria
    template_name = "red_social/auditoria/lista.html"
    context_object_name = "registros"
    ordering = ["-fecha_evento"]
    permission_required = "red_social.view_registroauditoria"


class RegistroAuditoriaDetailView(
    AccesoDenegadoMixin, LoginRequiredMixin, PermissionRequiredMixin, DetailView
):
    model = RegistroAuditoria
    template_name = "red_social/auditoria/detalle.html"
    context_object_name = "registro"
    permission_required = "red_social.view_registroauditoria"