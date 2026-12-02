# Ejecutar el proyecto

## Requisitos

- Python 3 instalado. Durante la instalación de Python, marcar **Add Python to PATH**.
- Conexión a Internet para consultar el pronóstico de Open-Meteo. Si no hay conexión, la página sigue funcionando, pero puede no mostrar clima.

## Instalación (Windows)

Abrir una terminal en la carpeta que contiene `manage.py`.

### 1. Crear y activar el entorno virtual

**Símbolo del sistema (CMD):**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Instalar dependencias

```cmd
python -m pip install -r requirements.txt
```

### 3. Crear las tablas de la base de datos

```cmd
python manage.py migrate
```

### 4. Cargar datos de demostración

```cmd
python manage.py cargar_datos_demo
```

Cuenta creada por el comando:

```text
Usuario: cliente_demo
Contraseña: cliente123
```

### 5. Crear administrador

```cmd
python manage.py createsuperuser
```

Completar el usuario, correo y contraseña que solicita la terminal.

### 6. Iniciar el servidor

```cmd
python manage.py runserver
```

Abrir en el navegador:

```text
Sitio: http://127.0.0.1:8000/
Administración: http://127.0.0.1:8000/admin/
```

## API REST

La API responde JSON y solo permite solicitudes `GET`.

```text
GET http://127.0.0.1:8000/api/experiencias/
GET http://127.0.0.1:8000/api/experiencias/?categoria=1
GET http://127.0.0.1:8000/api/experiencias/1/
```

- Solo muestra experiencias publicadas.
- Una experiencia inexistente o no publicada retorna `404`.
- POST, PUT, PATCH, DELETE, HEAD y OPTIONS retornan `405`.

Documentación más detallada: [docs/API.md](docs/API.md).

## Pruebas

```cmd
python manage.py test
```

## Si algo falla

| Problema | Probar esto |
| --- | --- |
| `python` no se reconoce | Cerrar y abrir la terminal. Si continúa, usar `py` en lugar de `python`, por ejemplo: `py -m pip install -r requirements.txt`. Si tampoco funciona, reinstalar Python marcando **Add Python to PATH**. |
| No se activa el entorno en PowerShell | Ejecutar `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y volver a ejecutar `.venv\Scripts\Activate.ps1`. |
| `No module named django` | Activar el entorno virtual y ejecutar `python -m pip install -r requirements.txt`. |
| `no such table` o errores de tablas | Ejecutar `python manage.py migrate`. |
| El puerto 8000 ya está ocupado | Ejecutar `python manage.py runserver 8001` y abrir `http://127.0.0.1:8001/`. |
| No aparece información del clima | Verificar conexión a Internet. La aplicación debería seguir funcionando sin el pronóstico. |
