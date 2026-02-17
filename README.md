# StudyingProject

Sistema de generacion de material de estudio impulsado por inteligencia artificial. Los usuarios pueden registrarse, iniciar sesion, generar contenido educativo estructurado a partir de un tema y gestionar sus temas favoritos.

<img width="1883" height="916" alt="3" src="https://github.com/user-attachments/assets/fe222b89-73c8-4d80-b908-a05efe04f117" />
<img width="1896" height="907" alt="2" src="https://github.com/user-attachments/assets/f2c0a71a-d887-436a-88f9-d2843ab9430f" />
<img width="1912" height="896" alt="1" src="https://github.com/user-attachments/assets/a292e24f-350d-44ba-9096-0fde32b997aa" />

## Tecnologias

- **Backend:** Django 5.2.11
- **API:** Django REST Framework
- **Base de datos:** SQLite3
- **IA:** OpenAI API (modelo `gpt-oss-20b`)
- **Autenticacion:** Sesiones con autenticacion por email
- **CORS:** django-cors-headers
- **Variables de entorno:** python-decouple

## Estructura del proyecto

```
studyproject/
├── studyingproject/          # Configuracion del proyecto Django
│   ├── settings.py           # Configuracion general
│   ├── urls.py               # Enrutamiento principal
│   ├── wsgi.py
│   └── asgi.py
├── mainsite/                 # Aplicacion principal
│   ├── models.py             # Modelos de datos
│   ├── views.py              # Vistas de la API
│   ├── serializers.py        # Serializadores DRF
│   ├── urls.py               # Rutas de autenticacion
│   ├── topic_urls.py         # Rutas de temas
│   ├── authentication.py     # Autenticacion personalizada
│   ├── admin.py              # Panel de administracion
│   └── migrations/
├── .env                      # Variables de entorno
├── .gitignore
├── manage.py
└── db.sqlite3
```

## Instalacion

1. Clonar el repositorio:
```bash
git clone <url-del-repositorio>
cd studyproject
```

2. Crear y activar entorno virtual:
```bash
python -m venv env
# Windows
env\Scripts\activate
# Linux/Mac
source env/bin/activate
```

3. Instalar dependencias:
```bash
pip install django djangorestframework django-cors-headers openai python-decouple
```

4. Configurar variables de entorno creando un archivo `.env` en la raiz del proyecto:
```
SECRET_KEY=tu-secret-key
DEBUG=True
OPENAI_API_KEY=tu-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
```

5. Aplicar migraciones:
```bash
python manage.py migrate
```

6. Crear superusuario (opcional):
```bash
python manage.py createsuperuser
```

7. Iniciar servidor:
```bash
python manage.py runserver
```

## Modelos de datos

### User (modelo personalizado)

Extiende `AbstractUser` de Django. Utiliza el **email como campo de autenticacion** en lugar del username.

| Campo      | Tipo          | Descripcion                    |
|------------|---------------|--------------------------------|
| `id`       | BigAutoField  | Identificador unico            |
| `username` | CharField     | Nombre de usuario              |
| `email`    | EmailField    | Email (unico, campo de login)  |
| `name`     | CharField     | Nombre                         |
| `lastname` | CharField     | Apellido                       |
| `password` | CharField     | Contrasena hasheada            |

### TopicStudy

Representa un tema de estudio generado por la IA. Se ordena por fecha de creacion descendente.

| Campo          | Tipo              | Descripcion                        |
|----------------|-------------------|------------------------------------|
| `id`           | BigAutoField      | Identificador unico                |
| `user`         | ForeignKey(User)  | Usuario que creo el tema           |
| `prompt`       | TextField         | Tema/prompt ingresado por el usuario |
| `created_at`   | DateTimeField     | Fecha de creacion                  |
| `favorited_by` | ManyToMany(User)  | Usuarios que marcaron como favorito |

### TopicPart

Cada tema se divide en partes estructuradas (entre 5 y 10). Se ordena por numero de parte.

| Campo         | Tipo                    | Descripcion           |
|---------------|-------------------------|-----------------------|
| `id`          | BigAutoField            | Identificador unico   |
| `topic`       | ForeignKey(TopicStudy)  | Tema al que pertenece |
| `part_number` | PositiveIntegerField    | Numero de parte       |
| `title`       | CharField               | Titulo de la seccion  |
| `content`     | TextField               | Contenido educativo   |

## Endpoints de la API

### Autenticacion

#### `POST /api/auth/register/`

Registra un nuevo usuario.

**Body:**
```json
{
    "username": "usuario1",
    "email": "usuario@example.com",
    "name": "Juan",
    "lastname": "Perez",
    "password": "mipassword123",
    "password2": "mipassword123"
}
```

**Respuesta (201):**
```json
{
    "message": "Usuario registrado exitosamente",
    "user": {
        "id": 1,
        "username": "usuario1",
        "email": "usuario@example.com",
        "name": "Juan",
        "lastname": "Perez"
    }
}
```

---

#### `POST /api/auth/login/`

Inicia sesion y establece una cookie de sesion.

**Body:**
```json
{
    "email": "usuario@example.com",
    "password": "mipassword123"
}
```

**Respuesta (200):**
```json
{
    "message": "Login exitoso",
    "user": {
        "id": 1,
        "username": "usuario1",
        "email": "usuario@example.com",
        "name": "Juan",
        "lastname": "Perez"
    }
}
```

---

#### `GET /api/auth/profile/`

Obtiene el perfil del usuario autenticado. Requiere sesion activa.

**Respuesta (200):**
```json
{
    "id": 1,
    "username": "usuario1",
    "email": "usuario@example.com",
    "name": "Juan",
    "lastname": "Perez"
}
```

---

### Temas de estudio

#### `POST /api/topics/generate/`

Genera material de estudio a partir de un tema usando IA. Requiere autenticacion.

**Body:**
```json
{
    "prompt": "La Revolucion Francesa"
}
```

**Respuesta (201):**
```json
{
    "id": 1,
    "prompt": "La Revolucion Francesa",
    "created_at": "2026-02-10T15:30:00.000000Z",
    "is_favorite": false,
    "parts": [
        {
            "id": 1,
            "part_number": 1,
            "title": "Contexto historico",
            "content": "La Francia del siglo XVIII era una monarquia absoluta..."
        },
        {
            "id": 2,
            "part_number": 2,
            "title": "Causas de la revolucion",
            "content": "Las principales causas fueron..."
        }
    ]
}
```

La IA genera entre 5 y 10 partes por tema, cada una con titulo y contenido educativo detallado.

---

#### `GET /api/topics/history/`

Obtiene el historial de temas generados por el usuario. Requiere autenticacion.

**Respuesta (200):**
```json
[
    {
        "id": 2,
        "prompt": "Segunda Guerra Mundial",
        "created_at": "2026-02-10T16:00:00.000000Z",
        "is_favorite": true,
        "parts": [...]
    },
    {
        "id": 1,
        "prompt": "La Revolucion Francesa",
        "created_at": "2026-02-10T15:30:00.000000Z",
        "is_favorite": false,
        "parts": [...]
    }
]
```

---

#### `POST /api/topics/<id>/favorite/`

Alterna el estado de favorito de un tema. Requiere autenticacion.

**Respuesta (200):**
```json
{
    "message": "Tema agregado a favoritos",
    "is_favorite": true
}
```

Si el tema ya estaba en favoritos, lo remueve:
```json
{
    "message": "Tema eliminado de favoritos",
    "is_favorite": false
}
```

---

#### `GET /api/topics/favorites/`

Obtiene la lista de temas marcados como favoritos. Requiere autenticacion.

**Respuesta (200):**
```json
[
    {
        "id": 2,
        "prompt": "Segunda Guerra Mundial",
        "created_at": "2026-02-10T16:00:00.000000Z",
        "is_favorite": true,
        "parts": [...]
    }
]
```

## Resumen de endpoints

| Metodo | Endpoint                             | Autenticacion | Descripcion                        |
|--------|--------------------------------------|---------------|------------------------------------|
| POST   | `/api/auth/register/`                | No            | Registro de usuario                |
| POST   | `/api/auth/login/`                   | No            | Inicio de sesion                   |
| GET    | `/api/auth/profile/`                 | Si            | Perfil del usuario                 |
| POST   | `/api/topics/generate/`              | Si            | Generar material de estudio con IA |
| GET    | `/api/topics/history/`               | Si            | Historial de temas del usuario     |
| POST   | `/api/topics/<id>/favorite/`         | Si            | Alternar favorito                  |
| GET    | `/api/topics/favorites/`             | Si            | Listar temas favoritos             |

## Funcionalidades principales

### 1. Autenticacion por email
El sistema utiliza un modelo de usuario personalizado donde el email es el campo principal de autenticacion en lugar del username tradicional de Django. La autenticacion se maneja mediante sesiones del lado del servidor.

### 2. Generacion de material de estudio con IA
El usuario envia un tema (prompt de hasta 500 caracteres) y la API se comunica con un modelo de IA que genera material de estudio estructurado. El contenido se divide automaticamente en entre 5 y 10 partes, cada una con un titulo descriptivo y contenido educativo detallado.

### 3. Historial de temas
Cada usuario puede consultar todos los temas que ha generado, ordenados del mas reciente al mas antiguo. Cada tema incluye todas sus partes con el contenido completo.

### 4. Sistema de favoritos
Los usuarios pueden marcar y desmarcar temas como favoritos. El sistema utiliza una relacion ManyToMany, lo que permite una gestion flexible. Tambien existe un endpoint dedicado para consultar unicamente los temas favoritos.

### 5. Panel de administracion
El panel de Django admin esta configurado con un `CustomUserAdmin` que permite gestionar usuarios con filtros por estado de staff y activo, y busqueda por email, username, nombre y apellido.

### 6. CORS habilitado
La API esta configurada para aceptar peticiones desde frontends corriendo en `localhost:3000` (React) y `localhost:5173` (Vite), con soporte para credenciales.

## Variables de entorno

| Variable          | Descripcion                       | Valor por defecto              |
|-------------------|-----------------------------------|--------------------------------|
| `SECRET_KEY`      | Clave secreta de Django           | Clave insegura de desarrollo   |
| `DEBUG`           | Modo de depuracion                | `True`                         |
| `OPENAI_API_KEY`  | Clave de API para el modelo de IA | Vacio                          |
| `OPENAI_BASE_URL` | URL base de la API de IA          | `https://api.openai.com/v1`   |
