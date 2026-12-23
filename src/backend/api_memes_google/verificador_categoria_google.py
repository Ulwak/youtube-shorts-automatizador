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

import os
import requests
import unicodedata
import time
import re
from dotenv import load_dotenv
import logging

log_gemini = logging.getLogger("gemini")
log_red = logging.getLogger("red")

def crear_y_realizar_peticion(url_gemini, extension, bytes_base64, categorias):
    categorias_cadena = ", ".join(n for n in categorias)
    if extension != "jpeg":
        extension = extension[-3:]
    cabecera = {
        "Content-Type" : "application/json"
    }
    #El prompt ubicado en "systemInstruction": "parts": "text" fue creado utilizando inteligencia artificial para hacer que la IA de
    #gemini unicamente devuelva una palabra y utilizarla para categorizar
    cuerpo = {
        "systemInstruction": {
            "parts": [
                {
                        "text": (
                            f"Sos un categorizador profesional de memes. Tu unica tarea es responder con una sola palabra de esta lista: {categorias_cadena}. Si la imagen contiene contenido sexual o insinuante, esta en ingles responde 'descartado'. Si la imagen no pertenece a ninguna categoria de la lista responde 'varios' No agregues puntos, saludos, ni explicaciones bajo ninguna circunstancia."
                    )
                }
            ]
        },
        "contents" : [
            {
                "parts" : [
                    {
                        "text" : f"Analiza esta imagen. Sos un categorizador profesional de memes. Tu unica tarea es responder con una sola palabra de esta lista: {categorias_cadena}. Si la imagen esta en ingles o contiene contenido sexual responde 'descartado'. Si la imagen no pertenece a ninguna categoria de la lista responde 'varios'. No agregues puntos, saludos, ni explicaciones bajo ninguna circunstancia."
                    },
                    {
                        "inlineData" : {
                            "mimeType" : f"image/{extension}" ,
                            "data" : f"{bytes_base64}"
                        }
                    }
                ]
            }
        ],
    }
    respuesta = requests.post(url_gemini, headers=cabecera, json=cuerpo, timeout=15)
    return respuesta

def obtener_a_que_pertenece(url_gemini, extension, bytes_base64, categorias):
    intentos = 0
    while True:
        try:
            respuesta = crear_y_realizar_peticion(url_gemini, extension, bytes_base64, categorias)
        except Exception as error_red:
            log_red.info(f"Error de red: {error_red}")
            respuesta = None
        if intentos == 5:
            print("Fallo de red, pasando al siguiente meme")
            return "descartado"
        if respuesta is None:
            print(f"Reintentando petición de red")
            intentos = intentos + 1
            time.sleep(5)
            continue
        if respuesta.status_code != 200:
            print(f"Fallo al realizar la peticion a Gemini {respuesta.status_code}")
            print(f"Respuesta del servidor: {respuesta.text}")
            if respuesta.status_code == 429:
                obtener_tiempo_espera = re.search(r"retry in (\d+\.\d+)s", respuesta.text)
                if obtener_tiempo_espera:
                    tiempo_espera = float(obtener_tiempo_espera.group(1)) + 1.0
                    print(f"Esperando {tiempo_espera} para reintentar y no saturar la API")
                    time.sleep(tiempo_espera)
                    continue
                else:
                    print(f"No se pudo obtener el tiempo de espera especificado por google. Se esperara 20 segundos por defecto para reintentar.")
                    time.sleep(20)
                    continue
            else:
                log_gemini.info(f"Respuesta gemini: {respuesta}")
                print("Error de conexion")
                return "descartado"
        else:
            intentos = 0
            gemini_respuesta = respuesta.json()
            categoria = gemini_respuesta["candidates"][0]["content"]["parts"][0]["text"]
            categoria = categoria.strip()
            categoria = categoria.lower()
            categoria = unicodedata.normalize("NFC", categoria)
            print(f"La IA respondio: {categoria}")
            for carpeta in categorias:
                carpeta_usuario = unicodedata.normalize("NFC", carpeta.strip().lower())
                if categoria == carpeta_usuario:
                    return carpeta
            return "descartado"

def llamada_api(extension, bytes_base64, categorias, desde_web, datos):
    if not desde_web:
        load_dotenv()
        gemini_clave = os.getenv("GEMINI")
    else:
        gemini_clave = datos[6]
    url_gemini = (f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent?key={gemini_clave}")
    categoria = obtener_a_que_pertenece(url_gemini ,extension, bytes_base64, categorias)
    return categoria