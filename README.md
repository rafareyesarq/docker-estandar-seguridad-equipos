# estandar-seguridad-equipos

> Un Dockerfile de Python que aplica las buenas prácticas básicas: caché de capas, contexto limpio y ejecución sin privilegios.

## El problema de negocio

Una empresa con 20 equipos de desarrollo pasa una auditoría de seguridad: hay contenedores que corren como root, imágenes con archivos `.env` dentro y pipelines de CI que tardan 15 minutos porque reinstalan todas las dependencias en cada cambio. Cada equipo escribe sus Dockerfiles a su manera.

**Lo que está en juego:** hallazgos de auditoría, riesgo de incidentes de seguridad, costo de minutos de CI y productividad de los desarrolladores.

**La decisión de arquitectura:** **definir un estándar de Dockerfile para toda la organización**, en el que cada práctica responda a un atributo de calidad (seguridad, productividad, observabilidad), y usarlo como plantilla base para todos los equipos.

## ¿Qué hace?

Una app Flask mínima que muestra **con qué usuario del sistema se está ejecutando el proceso**. Así puedes ver por ti mismo el efecto de correr un contenedor como `root` o como un usuario sin privilegios.

```
estandar-seguridad-equipos/
├── .dockerignore
├── Dockerfile
├── app.py
└── requirements.txt
```

## Cómo ejecutarlo

```bash
docker build -t python-bp .
docker run --rm -p 5050:5000 python-bp
```

Abre http://localhost:5050. Verás: *"Este proceso corre como el usuario: root"*.

> En macOS el puerto 5000 suele estar ocupado por el Receptor AirPlay; por eso publicamos el 5050 del host hacia el 5000 del contenedor.

## Las buenas prácticas aplicadas

### 1. Orden de capas para aprovechar la caché

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

Docker reutiliza una capa si nada de lo que la precede cambió. Las dependencias cambian poco y el código cambia mucho, así que se copian primero. Editar `app.py` no vuelve a ejecutar `pip install`, y el build pasa de minutos a segundos.

### 2. Variables de entorno de Python

```dockerfile
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
```

- `PYTHONDONTWRITEBYTECODE`: no genera archivos `.pyc`, que en un contenedor no aportan nada.
- `PYTHONUNBUFFERED`: los logs salen al instante por stdout, que es donde los recoge `docker logs` o un orquestador.

### 3. `.dockerignore`

Evita enviar al build `__pycache__`, `.git` o `.env`. Las imágenes son más pequeñas, los builds más rápidos y, sobre todo, **no se filtran secretos dentro de la imagen**.

### 4. `--no-cache-dir` y `python:3.12-slim`

Menos megas y menos paquetes, lo que significa menos superficie de ataque.

### 5. Usuario sin privilegios (el experimento)

El Dockerfile crea `appuser`, pero la línea `USER appuser` está **comentada a propósito**:

```dockerfile
RUN useradd --create-home appuser
##USER appuser
```

**Prueba esto:** quita el `##`, reconstruye la imagen y recarga la página. Ahora el proceso corre como `appuser`.

## La mirada del arquitecto

Estas prácticas parecen detalles, pero a escala se convierten en atributos de calidad:

| Práctica | Atributo de calidad |
|---|---|
| Orden de capas | **Productividad**: builds de CI más rápidos y baratos |
| `.dockerignore` | **Seguridad**: los secretos no viajan dentro del artefacto |
| Imagen `slim` | **Seguridad y costo**: menos CVEs, menos almacenamiento y transferencia |
| Usuario sin root | **Seguridad**: si alguien explota la app, no obtiene root dentro del contenedor |
| Logs sin buffer | **Observabilidad**: los logs llegan a tiempo al sistema centralizado |

Un arquitecto no escribe todos los Dockerfiles, pero **define el estándar** que el equipo sigue. Este proyecto puede servir como plantilla base para ese estándar.

## Para practicar

1. Activa `USER appuser` y confirma el cambio en la página.
2. Cambia el orden (`COPY . .` antes de `pip install`), edita `app.py` y reconstruye. Observa cuántas capas se vuelven a ejecutar.
3. Fija versiones en `requirements.txt` (por ejemplo `flask==3.1.*`). ¿Por qué importa la reproducibilidad?
4. Reemplaza el servidor de desarrollo de Flask por `gunicorn`. ¿Qué cambia en concurrencia y en robustez?
5. Pregunta de arquitectura: ¿cómo harías obligatorias estas prácticas en 20 equipos? (Pistas: imágenes base corporativas, linters como `hadolint`, escaneo de vulnerabilidades en CI.)
