# visuMed — Servidor de láminas histológicas

API REST que recibe archivos de microscopía (`.svs`, `.tif`, `.ndpi`, etc.), los convierte al formato **Deep Zoom** y los sirve para visualización con [OpenSeadragon](https://openseadragon.github.io/).

---

## Requisitos locales

- Python 3.12+
- libvips instalado y en el PATH del sistema ([binarios para Windows](https://github.com/libvips/build-win64-mxe/releases))

```bash
pip install -r requirements.txt
```

---

## Correr localmente

```bash
python app.py
```

El servidor queda disponible en `http://localhost:8080`.

> Para solo convertir un archivo sin levantar el servidor, usa `main.py`:
>
> ```bash
> python main.py
> ```
>
> Genera los archivos `.dzi` y `_files/` dentro de `output_demo/`.

---

## Despliegue en Railway

1. Sube el código a un repositorio GitHub (el `.gitignore` ya excluye los `.svs`)
2. En [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**
3. Railway detecta el `Dockerfile` automáticamente
4. En **Settings → Networking → Generate Domain** para obtener tu URL pública

> **Nota:** Railway en plan gratuito tiene almacenamiento efímero. Los archivos subidos se pierden al reiniciar el contenedor. Para persistencia usa un volumen (plan Pro) o almacena los tiles en S3/R2.

---

## Endpoints

### `POST /upload`

Recibe un archivo de microscopía y lanza la conversión en segundo plano.

**Request** — `multipart/form-data`

| Campo  | Tipo | Descripción                                                |
| ------ | ---- | ---------------------------------------------------------- |
| `file` | File | Archivo `.svs`, `.tif`, `.tiff`, `.ndpi`, `.scn` o `.mrxs` |

**Response `202`**

```json
{
  "message": "Archivo recibido. Conversión en progreso.",
  "nombre_base": "CMU-1",
  "status_url": "/status/CMU-1",
  "dzi_url": "/slides/CMU-1.dzi"
}
```

---

### `GET /status/{nombre_base}`

Consulta el estado de una conversión.

**Response `200`**

```json
{
  "nombre_base": "CMU-1",
  "status": "processing" | "done" | "error: <mensaje>",
  "dzi_url": "/slides/CMU-1.dzi"
}
```

| Status       | Significado           |
| ------------ | --------------------- |
| `processing` | Conversión en curso   |
| `done`       | Listo para visualizar |
| `error: ...` | Falló la conversión   |

---

### `GET /slides/{filename}`

Sirve los archivos generados: el manifiesto `.dzi` y los tiles de imagen.

| Ejemplo de URL                    | Descripción                             |
| --------------------------------- | --------------------------------------- |
| `/slides/CMU-1.dzi`               | Manifiesto principal para OpenSeadragon |
| `/slides/CMU-1_files/12/3_4.jpeg` | Tile individual                         |

---

## Ejemplo de integración frontend

```javascript
const API = "https://tu-proyecto.up.railway.app";

// 1. Subir el archivo
const form = new FormData();
form.append("file", archivoSVS);
const { nombre_base, status_url } = await fetch(`${API}/upload`, {
  method: "POST",
  body: form,
}).then((r) => r.json());

// 2. Polling hasta que termine
const intervalo = setInterval(async () => {
  const { status } = await fetch(`${API}${status_url}`).then((r) => r.json());
  if (status === "done") {
    clearInterval(intervalo);
    // 3. Abrir en OpenSeadragon
    OpenSeadragon({
      id: "visor",
      tileSources: `${API}/slides/${nombre_base}.dzi`,
      prefixUrl:
        "https://cdn.jsdelivr.net/npm/openseadragon@4.1/build/openseadragon/images/",
    });
  }
}, 4000);
```

---

## Formatos soportados

| Extensión        | Formato          |
| ---------------- | ---------------- |
| `.svs`           | Aperio           |
| `.ndpi`          | Hamamatsu        |
| `.tif` / `.tiff` | TIFF multipágina |
| `.scn`           | Leica            |
| `.mrxs`          | MIRAX            |
