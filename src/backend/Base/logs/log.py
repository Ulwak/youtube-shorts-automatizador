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

import logging

registro_logs = {
    "youtube": "youtube.log",
    "red": "red.log",
    "shorts": "shorts.log",
    "database": "database.log",
    "inputs_usuario": "inputs_usuario.log",
    "descarga_memes": "descarga_memes.log",
    "api_gemini": "gemini.log",
    "ejecucion": "ejecucion.log",
    "selector": "selector.log",
    "ensamblador": "ensamblador.log",
    "duracion": "duracion.log",
    "recursos": "recursos.log"
}

def crear_logs(ruta_raiz):
    ruta_logs = ruta_raiz / "logs"
    ruta_logs.mkdir(parents=True, exist_ok=True)
    logs = {}
    for nombre, archivo in registro_logs.items():
        #crea el log
        log = logging.getLogger(nombre)
        #define el nivel del log
        log.setLevel(logging.INFO)
        #comprueba si ya hay handlers del log para evitar duplicado
        if not log.hasHandlers():
        
            escritor = logging.FileHandler(
                ruta_logs / archivo,
                encoding="utf-8"
            )

            formato = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s"
            )

            escritor.setFormatter(formato)
            log.addHandler(escritor)
        
        logs[nombre] = log
    return logs
        