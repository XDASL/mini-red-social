# Mini-red Social — Backend Django (Evaluación N.° 4)

Sistema web CRUD y API REST desarrollado con Django 5.2, Django REST Framework y MySQL. En esta entrega acumulativa se incorporan autenticación mediante sesiones de Django, autorización basada en permisos y grupos, protección de vistas y endpoints, configuración segura mediante variables de entorno y documentación automática OpenAPI con `drf-yasg` (Swagger UI y ReDoc).

## Tecnologías y versiones principales
- Python 3.12+ / Django 5.2.18
- Django REST Framework 3.18.3
- `drf-yasg` (Swagger UI y ReDoc / OpenAPI 2.0)
- MySQL (Wampserver) + `mysqlclient` 2.3.0
- `python-decouple` 3.8

## Módulos del sistema
- **PerfilAcceso:** Roles o perfiles de acceso de negocio (`Administrador`, `Moderador`, `Usuario Base`).
- **Usuario:** Entidad de usuario de negocio asociada a un perfil de acceso.
- **Publicacion:** Publicaciones de la comunidad. En la API REST, `DELETE` realiza borrado lógico (`estado="Archivada"`, `habilitado=False`) y registra el evento en auditoría.
- **Interaccion:** Likes, comentarios y compartidos asociados a usuarios y publicaciones.
- **RegistroAuditoria:** Bitácora automática de operaciones CRUD web y archivado por API (solo lectura en web).

## Seguridad, autenticación y permisos
- **Sesiones de Django:** Login en `/login/` y logout por `POST` en `/logout/`. Sesiones con expiración por inactividad (`SESSION_COOKIE_AGE = 1800`), cierre al salir del navegador (`SESSION_EXPIRE_AT_BROWSER_CLOSE = True`) y cookies `HttpOnly`.
- **Vistas web (CBV):** La ruta `/` (Bienvenida) es pública. Las 22 vistas de gestión utilizan `LoginRequiredMixin` y `PermissionRequiredMixin` junto con `AccesoDenegadoMixin` (redirige a `/login/` si no hay sesión, o devuelve HTTP `403` con `templates/403.html` si el usuario autenticado no tiene permisos).
- **API REST:** Protegida con `SessionAuthentication`, `BasicAuthentication` y la clase `PermisosModeloCRUD`, que exige también `view_<modelo>` para operaciones `GET`/`HEAD`.
- **Grupos configurados en `/admin/`:**
  - `Lectores`: solo lectura en `publicacion` e `interaccion`.
  - `Moderadores`: CRUD completo en `publicacion` e `interaccion`, y solo lectura en `usuario`, `perfilacceso` y `registroauditoria`.
- **Configuración segura:** `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` y credenciales de MySQL están desacopladas en `.env` (excluido en `.gitignore`). Se incluye `.env.example` como plantilla sin secretos.

## Documentación de la API (OpenAPI)
- **Swagger UI:** `/swagger/`
- **ReDoc:** `/redoc/`
- **Esquema JSON / YAML:** `/swagger.json` y `/swagger.yaml`
- **API navegable DRF:** `/api/`

## Instalación local
1. Clonar el repositorio y crear el entorno virtual:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt