from django.shortcuts import render
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from rest_framework import viewsets, status
from rest_framework.response import Response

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
# API REST (VIEWSETS ACUMULATIVOS)
# ==========================================
class PerfilAccesoViewSet(viewsets.ModelViewSet):
    queryset = PerfilAcceso.objects.all()
    serializer_class = PerfilAccesoSerializer


class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer


class PublicacionViewSet(viewsets.ModelViewSet):
    queryset = Publicacion.objects.filter(habilitado=True)
    serializer_class = PublicacionSerializer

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
            detalle=f"La publicación '{publicacion.contenido[:20]}...' fue archivada.",
        )

        return Response(
            {"mensaje": "Publicación archivada y auditada correctamente."},
            status=status.HTTP_200_OK,
        )


class InteraccionViewSet(viewsets.ModelViewSet):
    queryset = Interaccion.objects.all()
    serializer_class = InteraccionSerializer


class RegistroAuditoriaViewSet(viewsets.ModelViewSet):
    queryset = RegistroAuditoria.objects.all()
    serializer_class = RegistroAuditoriaSerializer


class PerfilAccesoListView(ListView):
    model = PerfilAcceso
    template_name = "red_social/perfiles/lista.html"
    context_object_name = "perfiles"
    ordering = ["id"]


class PerfilAccesoDetailView(DetailView):
    model = PerfilAcceso
    template_name = "red_social/perfiles/detalle.html"
    context_object_name = "perfil"


class PerfilAccesoCreateView(CreateView):
    model = PerfilAcceso
    form_class = PerfilAccesoForm
    template_name = "red_social/perfiles/formulario.html"
    success_url = reverse_lazy("perfil_lista")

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
            detalle=f"Se creó el perfil '{self.object.nombre}'.",
        )
        messages.success(self.request, "Perfil de acceso creado correctamente.")
        return response


class PerfilAccesoUpdateView(UpdateView):
    model = PerfilAcceso
    form_class = PerfilAccesoForm
    template_name = "red_social/perfiles/formulario.html"
    success_url = reverse_lazy("perfil_lista")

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
            detalle=f"Se actualizó el perfil '{self.object.nombre}'.",
        )
        messages.success(self.request, "Perfil de acceso actualizado correctamente.")
        return response


class PerfilAccesoDeleteView(DeleteView):
    model = PerfilAcceso
    template_name = "red_social/perfiles/confirmar_eliminar.html"
    context_object_name = "perfil"
    success_url = reverse_lazy("perfil_lista")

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
            detalle=f"Se eliminó el perfil '{obj_nombre}'.",
        )
        messages.success(self.request, "Perfil de acceso eliminado correctamente.")
        return response


class UsuarioListView(ListView):
    model = Usuario
    template_name = "red_social/usuarios/lista.html"
    context_object_name = "usuarios"
    ordering = ["-created_at"]


class UsuarioDetailView(DetailView):
    model = Usuario
    template_name = "red_social/usuarios/detalle.html"
    context_object_name = "usuario"


class UsuarioCreateView(CreateView):
    model = Usuario
    form_class = UsuarioForm
    template_name = "red_social/usuarios/formulario.html"
    success_url = reverse_lazy("usuario_lista")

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
            detalle=f"Se registró el usuario '{self.object.nombre}' ({self.object.rut}).",
        )
        messages.success(self.request, "Usuario registrado correctamente.")
        return response


class UsuarioUpdateView(UpdateView):
    model = Usuario
    form_class = UsuarioForm
    template_name = "red_social/usuarios/formulario.html"
    success_url = reverse_lazy("usuario_lista")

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
            detalle=f"Se actualizaron los datos de '{self.object.nombre}'.",
        )
        messages.success(self.request, "Usuario actualizado correctamente.")
        return response


class UsuarioDeleteView(DeleteView):
    model = Usuario
    template_name = "red_social/usuarios/confirmar_eliminar.html"
    context_object_name = "usuario"
    success_url = reverse_lazy("usuario_lista")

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
            detalle=f"Se eliminó el usuario '{obj_nombre}'.",
        )
        messages.success(self.request, "Usuario eliminado correctamente.")
        return response


class PublicacionListView(ListView):
    model = Publicacion
    template_name = "red_social/publicaciones/lista.html"
    context_object_name = "publicaciones"
    ordering = ["-created_at"]


class PublicacionDetailView(DetailView):
    model = Publicacion
    template_name = "red_social/publicaciones/detalle.html"
    context_object_name = "publicacion"


class PublicacionCreateView(CreateView):
    model = Publicacion
    form_class = PublicacionForm
    template_name = "red_social/publicaciones/formulario.html"
    success_url = reverse_lazy("publicacion_lista")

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
            detalle=f"Nueva publicación de {self.object.autor.nombre}.",
        )
        messages.success(self.request, "Publicación creada correctamente.")
        return response


class PublicacionUpdateView(UpdateView):
    model = Publicacion
    form_class = PublicacionForm
    template_name = "red_social/publicaciones/formulario.html"
    success_url = reverse_lazy("publicacion_lista")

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
            detalle=f"Publicación #{self.object.id} modificada.",
        )
        messages.success(self.request, "Publicación actualizada correctamente.")
        return response


class PublicacionDeleteView(DeleteView):
    model = Publicacion
    template_name = "red_social/publicaciones/confirmar_eliminar.html"
    context_object_name = "publicacion"
    success_url = reverse_lazy("publicacion_lista")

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
            detalle=f"Se eliminó la publicación #{obj_id}.",
        )
        messages.success(self.request, "Publicación eliminada correctamente.")
        return response


class InteraccionListView(ListView):
    model = Interaccion
    template_name = "red_social/interacciones/lista.html"
    context_object_name = "interacciones"
    ordering = ["-created_at"]


class InteraccionDetailView(DetailView):
    model = Interaccion
    template_name = "red_social/interacciones/detalle.html"
    context_object_name = "interaccion"


class InteraccionCreateView(CreateView):
    model = Interaccion
    form_class = InteraccionForm
    template_name = "red_social/interacciones/formulario.html"
    success_url = reverse_lazy("interaccion_lista")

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
            detalle=f"{self.object.tipo_interaccion} en Publicación #{self.object.publicacion.id}.",
        )
        messages.success(self.request, "Interacción registrada correctamente.")
        return response


class InteraccionUpdateView(UpdateView):
    model = Interaccion
    form_class = InteraccionForm
    template_name = "red_social/interacciones/formulario.html"
    success_url = reverse_lazy("interaccion_lista")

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
            detalle=f"Interacción #{self.object.id} modificada.",
        )
        messages.success(self.request, "Interacción actualizada correctamente.")
        return response


class InteraccionDeleteView(DeleteView):
    model = Interaccion
    template_name = "red_social/interacciones/confirmar_eliminar.html"
    context_object_name = "interaccion"
    success_url = reverse_lazy("interaccion_lista")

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
            detalle=f"Se eliminó la interacción #{obj_id}.",
        )
        messages.success(self.request, "Interacción eliminada correctamente.")
        return response


class RegistroAuditoriaListView(ListView):
    model = RegistroAuditoria
    template_name = "red_social/auditoria/lista.html"
    context_object_name = "registros"
    ordering = ["-fecha_evento"]


class RegistroAuditoriaDetailView(DetailView):
    model = RegistroAuditoria
    template_name = "red_social/auditoria/detalle.html"
    context_object_name = "registro"
