from django import forms
from django.contrib.auth.hashers import make_password
from .models import PerfilAcceso, Usuario, Publicacion, Interaccion


class PerfilAccesoForm(forms.ModelForm):
    class Meta:
        model = PerfilAcceso
        fields = ["nombre", "descripcion", "habilitado"]
        widgets = {
            "nombre": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ej: Administrador, Moderador, Usuario Base",
                }
            ),
            "descripcion": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Describe los permisos y alcance de este perfil...",
                }
            ),
            "habilitado": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["descripcion"].required = False


class UsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["rut", "nombre", "correo", "contrasenia", "perfil", "habilitado"]
        widgets = {
            "rut": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ej: 12.345.678-9",
                }
            ),
            "nombre": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ingrese nombre y apellidos",
                }
            ),
            "correo": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "usuario@ejemplo.cl",
                }
            ),
            "contrasenia": forms.PasswordInput(
                render_value=True,
                attrs={
                    "class": "form-control",
                    "placeholder": "Ingrese una contraseña segura",
                },
            ),
            "perfil": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "habilitado": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["perfil"].queryset = PerfilAcceso.objects.filter(habilitado=True)
        self.fields["perfil"].empty_label = "Seleccione un perfil de acceso..."

    def save(self, commit=True):
        usuario = super().save(commit=False)
        raw_password = self.cleaned_data.get("contrasenia")
        if raw_password and not raw_password.startswith("pbkdf2_"):
            usuario.contrasenia = make_password(raw_password)
        if commit:
            usuario.save()
        return usuario


class PublicacionForm(forms.ModelForm):
    class Meta:
        model = Publicacion
        fields = ["autor", "contenido", "visibilidad", "estado", "habilitado"]
        widgets = {
            "autor": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "contenido": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "¿Qué deseas compartir con la comunidad?",
                }
            ),
            "visibilidad": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "estado": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "habilitado": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["autor"].queryset = Usuario.objects.filter(habilitado=True)
        self.fields["autor"].empty_label = "Seleccione el autor..."


class InteraccionForm(forms.ModelForm):
    class Meta:
        model = Interaccion
        fields = [
            "usuario",
            "publicacion",
            "tipo_interaccion",
            "comentario",
            "habilitado",
        ]
        widgets = {
            "usuario": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "publicacion": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "tipo_interaccion": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "comentario": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Escribe un comentario (obligatorio si el tipo es Comentario)...",
                }
            ),
            "habilitado": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["usuario"].queryset = Usuario.objects.filter(habilitado=True)
        self.fields["usuario"].empty_label = "Seleccione el usuario..."
        self.fields["publicacion"].queryset = Publicacion.objects.filter(
            habilitado=True
        )
        self.fields["publicacion"].empty_label = "Seleccione la publicación..."

    def clean(self):
        cleaned_data = super().clean()
        tipo = cleaned_data.get("tipo_interaccion")
        comentario = cleaned_data.get("comentario")
        if tipo == "Comentario" and not (comentario and comentario.strip()):
            self.add_error(
                "comentario",
                "Debe ingresar un texto cuando el tipo de interacción es Comentario.",
            )
        return cleaned_data
