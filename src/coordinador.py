# Copyright 2026 Ulises Lazzarini
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import sys
import subprocess
import webbrowser
from threading import Timer
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from pathlib import Path

ruta_armador = Path(__file__).parent / "backend" / "armador.py"

server = Flask(__name__, template_folder="frontend/templates", static_folder="frontend/static")
CORS(server)

def abrir_navegador():
    webbrowser.open_new("http://localhost:8080/")

@server.route("/")
def cargar_index():
    return render_template("index.html")

@server.route("/ensamblar-short", methods=["POST"])
def llamar_armador():
    respuesta_json = request.get_json()
    datos = [
        str(respuesta_json.get("respaldar_db")),
        str(respuesta_json.get("reutilizar_memes")),
        str(respuesta_json.get("pub_yt")),
        str(respuesta_json.get("pub_fb")),
        str(respuesta_json.get("pub_ig")),
        str(respuesta_json.get("pub_tt")),
        str(respuesta_json.get("api_key_gemini")),
        str(respuesta_json.get("cantidad_shorts"))
    ]

    inputs = "\n".join(datos) + "\n"
    
    short = subprocess.run(
        [sys.executable, str(ruta_armador), "Desde Web"],
        input = inputs,
        capture_output = True,
        text = True
        )
    
    id_del_short = short.stdout.strip().splitlines()

    url_shorts = [linea for linea in id_del_short if "youtube.com" in linea]

    if url_shorts:
        return jsonify({"respuesta": url_shorts})
    else:
        return jsonify({"respuesta": "Fallo la subida del short"})

@server.route("/test", methods=["GET"])
def texto():
    return jsonify({"respuesta": f"{5 * 3}"})

if __name__ == '__main__':
    Timer(2, abrir_navegador).start()
    server.run(debug=False, use_reloader=False,  port=8080)