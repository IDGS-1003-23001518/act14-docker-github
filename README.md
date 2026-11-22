# ACT 14 - Docker Image en GitHub

API FastAPI de ejemplo para probar dependencias, pruebas unitarias, GitHub Actions, publicación de imagen en GHCR y ejecución local con Docker.

## Estructura
- `requirements.txt`: dependencias de producción usadas por la imagen Docker.
- `requirements-dev.txt`: dependencias de desarrollo, pytest y cliente de pruebas.
- `tests/test_api.py`: pruebas unitarias para `/` y `/health`.
- `.github/workflows/docker-image.yml`: job de pruebas y job de publicación en GHCR.
- `Dockerfile`: imagen Python 3.12 que expone la API en el puerto 8000.

## Ejecutar localmente
Desde esta carpeta:

```console
py -m pip install -r requirements-dev.txt
py -m pytest -v
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

En otra terminal, consultar `http://localhost:8000/` o `http://localhost:8000/health`.

## Publicar en GitHub
Crea un repositorio público llamado `act14-docker-github`, añade el remoto, y sube la rama `main`. Cada push a `main` primero ejecuta las pruebas. Si el job de pruebas termina correctamente, el segundo job construye y publica `ghcr.io/USUARIO/act14-docker-github:latest`.

El workflow usa `GITHUB_TOKEN` y requiere `packages: write`. En pull requests se ejecutan las pruebas; no se inicia sesión ni se publica la imagen.

```console
git init
git config --local user.name "USUARIO"
git config --local user.email "CORREO_DE_GITHUB"
git add .
git commit -m "Add API tests and Docker image workflow"
git branch -M main
git remote add origin https://github.com/USUARIO/act14-docker-github.git
git push -u origin main
```

## Descargar y ejecutar la imagen
Reemplaza `USUARIO` con el propietario real del repositorio. El paquete de GHCR puede requerir `docker login ghcr.io` si no es público.

```console
docker pull ghcr.io/USUARIO/act14-docker-github:latest
docker run -d --name act14-api -p 8000:8000 ghcr.io/USUARIO/act14-docker-github:latest
curl http://localhost:8000/
curl http://localhost:8000/health
```

La respuesta raíz debe incluir el mensaje de la API y la versión `1.0.0`; `/health` devuelve `status: ok`.
## Versionado de la API y las imágenes

Esta práctica agrega el endpoint `GET /version` y publica una imagen por cada etiqueta Git. Los pushes a `master` siguen generando `:latest`; los tags que empiezan con `v` generan la etiqueta correspondiente, por ejemplo `:v1.0.0`.

### Publicar la versión 1.0.0

El código actualmente devuelve `1.0.0` en `/` y `/version`. Ejecuta las pruebas, guarda los cambios y crea el tag antes de cambiar el código a v2:

```console
py -m pytest -v
git add app/main.py tests/test_api.py .github/workflows/docker-image.yml README.md
git commit -m "Add API version endpoint and versioned image tags"
git tag -a v1.0.0 -m "Release API v1.0.0"
git push origin master
git push origin v1.0.0
```

En GitHub Actions, el push del tag ejecuta las pruebas y publica `ghcr.io/idgs-1003-23001518/act14-docker-github:v1.0.0`.

### Publicar la versión 2.0.0

Actualiza `APP_VERSION` a `2.0.0` en `app/main.py`; cambia el mensaje raíz para identificar la v2. Actualiza las pruebas para que `/`, `/version` esperen `2.0.0`. Luego:

```console
py -m pytest -v
git add app/main.py tests/test_api.py
git commit -m "Release API v2.0.0"
git tag -a v2.0.0 -m "Release API v2.0.0"
git push origin master
git push origin v2.0.0
```

El tag v2 hace que Actions publique `ghcr.io/idgs-1003-23001518/act14-docker-github:v2.0.0`. Revisa las ejecuciones con `gh run list --limit 5` y confirma el job de pruebas y el de publicación.

### Ejecutar ambas versiones en paralelo

```console
docker pull ghcr.io/idgs-1003-23001518/act14-docker-github:v1.0.0
docker pull ghcr.io/idgs-1003-23001518/act14-docker-github:v2.0.0
docker run -d --name act14-api-v1 -p 8101:8000 ghcr.io/idgs-1003-23001518/act14-docker-github:v1.0.0
docker run -d --name act14-api-v2 -p 8102:8000 ghcr.io/idgs-1003-23001518/act14-docker-github:v2.0.0
curl http://localhost:8101/version
curl http://localhost:8102/version
curl http://localhost:8101/health
curl http://localhost:8102/health
docker ps
```

El contenedor v1 debe responder versión `1.0.0` en el puerto 8101; v2 debe responder `2.0.0` en el 8102. Ambos exponen el puerto 8000 dentro del contenedor, mientras cada uno usa un puerto distinto en Windows. Para limpiar al terminar, usa `docker rm -f act14-api-v1 act14-api-v2`.
