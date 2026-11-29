# ACT 16 - Despliegue continuo en Kubernetes con kind

Este ejercicio agrega un workflow manual de GitHub Actions que toma una imagen versionada desde GHCR y la despliega en el clúster kind `devops-clase` del runner Windows autohospedado.

## Qué automatiza

`.github/workflows/deploy.yml` descarga el repositorio, comprueba Docker/kind/kubectl y el clúster, descarga la versión elegida de GHCR, la etiqueta para el nodo kind, carga esa imagen al clúster, aplica los manifiestos en `staging` y espera el rollout. No crea el clúster: el clúster y los namespaces se preparan antes en el equipo del runner.

## Preparación local del clúster

En CMD, antes de iniciar el runner:

```cmd
docker info
kind get clusters
kubectl config use-context kind-devops-clase
kubectl get nodes
kubectl get namespaces
kubectl create namespace staging
kubectl create namespace production
kubectl get namespaces
```

Si un namespace ya existe, no lo vuelvas a crear; confirma con `kubectl get namespaces`. Debe existir `staging` para el workflow. `production` se crea para completar el ejercicio, pero este workflow solo despliega a `staging`.

## Runner Windows autohospedado

En el repositorio GitHub abre **Settings > Actions > Runners > New self-hosted runner > Windows x64**. Sigue los comandos que GitHub muestra para descargar y configurar el runner. Esos comandos contienen un token temporal único: no se comparte ni se copia desde otra cuenta. Configura el runner dentro de una carpeta dedicada y arráncalo con `run.cmd` desde esa misma carpeta. Deja la ventana abierta mientras corren los jobs.

El runner debe ejecutarse en el mismo usuario de Windows que tiene Docker Desktop, kind y kubectl configurados, y debe poder usar el clúster `kind-devops-clase`. Comprueba en GitHub que aparece **Idle/Online** antes de lanzar el workflow. Si `run.cmd` no se encuentra, vuelve a la carpeta donde descargaste el runner; no es un comando global.

Los comandos del workflow usan el shell CMD para no depender de la política de ejecución de PowerShell de Windows. No es necesario debilitar esa política para ejecutar el despliegue.

## Publicar y ejecutar el workflow

Guarda y publica `k8s/deployment.yaml`, `k8s/service.yaml`, y `.github/workflows/deploy.yml` en `master`. En GitHub abre **Actions > Despliegue Kubernetes en kind > Run workflow**, selecciona `v1.0.0` o `v2.0.0` y ejecuta. El runner descarga la imagen pública `ghcr.io/idgs-1003-23001518/act14-docker-github:<version>`.

El `Deployment` crea el Pod de `tienda-api`; el `Service` ofrece el punto de acceso interno `tienda-service`. La opción `imagePullPolicy: IfNotPresent` junto con `kind load docker-image` usa la imagen cargada en los nodos.

## Verificar en CMD

```cmd
kubectl get pods -n staging
kubectl get deployments -n staging
kubectl get services -n staging
kubectl rollout status deployment/tienda-api -n staging --timeout=120s
kubectl get pods,deployments,services -n staging
kubectl get deployment tienda-api -n staging -o jsonpath="{.spec.template.spec.containers[0].image}"
kubectl port-forward -n staging service/tienda-service 8081:8000
```

Deja abierto el port-forward. En navegador visita `http://localhost:8081/docs`; también puedes consultar `/version` y `/health`.

## Evidencia

1. `docker info`, clúster `devops-clase`, nodo Ready y namespaces.
2. Runner Windows mostrado Online/Idle en GitHub.
3. Workflow ejecutado manualmente con la versión seleccionada.
4. Jobs de descarga, carga, despliegue y rollout completados.
5. `kubectl get pods,deployments,services -n staging` y endpoint del Service.
6. Port-forward y API visible en `/docs` o respuestas de `/version` y `/health`.
