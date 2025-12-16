# Sistema de Punto de Venta (POS) con Django

Sistema de gestión de ventas e inventario desarrollado en Python y Django. Utiliza una interfaz moderna basada en **AdminLTE 3** y configuración segura mediante **TOML**.

## Características
- Gestión de Productos y Clientes.
- Registro de Ventas con interfaz dinámica (AJAX/jQuery).
- Dashboard con gráficas de rendimiento (Chart.js).
- Configuración segura de credenciales.

## Requisitos Previos
* **Sistema Operativo:** Windows 10/11 (Recomendado) o Linux.
* **Python:** Versión 3.11 o superior instalada.
* **Red:** IP Fija recomendada en el servidor.
* **Puerto:** El sistema usará el puerto `8080` (debe estar libre).

## Instalación

Sigue estos pasos para levantar el proyecto en tu máquina local:

### 1. Clonar el repositorio
git clone https://github.com/DGKaxu/PuntoVentaPW.git
cd PuntoVenta

### 2. Crear y activar un entorno virtual
#### EN WINDOWS
python -m venv venv
.\venv\Scripts\activate

#### EN MAC/LINUX
python3 -m venv venv
source venv/bin/activate

### 3. Instalar dependencias
pip install -r requirements.txt

### 4. Configuracion de seguridad (Importante)
Este proyecto utiliza secrets.toml para manejar claves secretas. Este archivo no se incluye en el repositorio por seguridad.
- Crea un archivo llamado secrets.toml en la carpeta raíz (junto a manage.py).
- Pega el siguiente contenido y modifica los valores si es necesario:

[django]
# Cambia esto por una clave aleatoria larga en producción
secret_key = "django-insecure-clave-de-desarrollo-local"
debug = false
allowed_hosts = ["*"]

[database]
name = "db.sqlite3"

### 5. Migra la base de datos
python manage.py migrate

### 6. Crear un superusuario
Para poder acceder al panel de administracion de django:
python manage.py createsuperuser

## Ejecutar proyecto
Una vez instalado, inicia el servidor de desarrollo:

python run_server.py

Abre tu navegador en: http://<ip que te muestra en la terminal>:8080 

## Configurar Firewall de Windows
Para que otras computadoras (cajeros, tablets) puedan entrar al sistema:

- Vaya al Panel de Control > Firewall de Windows Defender.
- Seleccione "Configuración Avanzada".
- En "Reglas de Entrada", cree una Nueva Regla.
- Seleccione Puerto > TCP > Escriba 8080.
- Seleccione "Permitir la conexión".
- Póngale nombre: "Permiso Punto de Venta".

Esto es crusial si se quiere acceder al punto venta desde otro dispositivo o cajero.

## Estructura del proyecto
- ventas/: Lógica principal del sistema.
- static/: Archivos CSS/JS (AdminLTE).
- templates/: Archivos HTML.
- secrets.toml: Configuración sensible (Ignorado por Git).

## Autores 
- Rios Cortes Victor Israel
- Hernandez Diaz Uri