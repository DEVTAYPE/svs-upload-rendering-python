import os
import threading
import pyvips
from flask import Flask, request, jsonify, send_from_directory, abort
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "./uploads"
OUTPUT_FOLDER = "./output"
ALLOWED_EXTENSIONS = {"svs", "tif", "tiff", "ndpi", "scn", "mrxs"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Guarda el estado de cada conversión: { nombre_base: "processing" | "done" | "error" }
conversion_status = {}
conversion_lock = threading.Lock()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def convertir_en_hilo(ruta_svs, nombre_base):
    try:
        image = pyvips.Image.new_from_file(ruta_svs, access="sequential")
        ruta_salida = os.path.join(OUTPUT_FOLDER, nombre_base)
        image.dzsave(ruta_salida)
        with conversion_lock:
            conversion_status[nombre_base] = "done"
        print(f"[OK] Conversión completada: {nombre_base}")
    except Exception as e:
        with conversion_lock:
            conversion_status[nombre_base] = f"error: {e}"
        print(f"[ERROR] {nombre_base}: {e}")


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No se envió ningún archivo"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Nombre de archivo vacío"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Tipo de archivo no permitido"}), 400

    filename = secure_filename(file.filename)
    nombre_base = os.path.splitext(filename)[0]
    ruta_svs = os.path.join(UPLOAD_FOLDER, filename)

    file.save(ruta_svs)

    with conversion_lock:
        conversion_status[nombre_base] = "processing"

    hilo = threading.Thread(target=convertir_en_hilo, args=(ruta_svs, nombre_base), daemon=True)
    hilo.start()

    return jsonify({
        "message": "Archivo recibido. Conversión en progreso.",
        "nombre_base": nombre_base,
        "status_url": f"/status/{nombre_base}",
        "dzi_url": f"/slides/{nombre_base}.dzi"
    }), 202


@app.route("/status/<nombre_base>", methods=["GET"])
def status(nombre_base):
    with conversion_lock:
        estado = conversion_status.get(nombre_base)

    if estado is None:
        return jsonify({"error": "No existe ese archivo"}), 404

    return jsonify({
        "nombre_base": nombre_base,
        "status": estado,
        "dzi_url": f"/slides/{nombre_base}.dzi" if estado == "done" else None
    })


@app.route("/slides/<path:filename>")
def serve_slide(filename):
    # Sirve tanto el .dzi como los tiles en _files/
    try:
        return send_from_directory(os.path.abspath(OUTPUT_FOLDER), filename)
    except FileNotFoundError:
        abort(404)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)
