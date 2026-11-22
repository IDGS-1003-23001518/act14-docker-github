from fastapi import FastAPI

APP_VERSION = "2.0.0"

app = FastAPI(title="Act 14 Docker en GitHub", version=APP_VERSION)


@app.get("/")
def read_root():
    return {"mensaje": "API versión 2 lista en GitHub Container Registry", "version": APP_VERSION}


@app.get("/version")
def read_version():
    return {"version": APP_VERSION}


@app.get("/health")
def health_check():
    return {"status": "ok", "version": APP_VERSION}
