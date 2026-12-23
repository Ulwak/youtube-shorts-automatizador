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

import subprocess
import pillow_avif
import shutil
from logging import getLogger
from PIL import Image

ANCHO_DE_VIDEO = 1080
ALTO_DE_VIDEO = 1920
DURACION_DEL_SHORT = 15
TAMAÑO_MEME_SUPERIOR_INFERIOR = (int(ANCHO_DE_VIDEO * 0.85), int(ALTO_DE_VIDEO * 0.30))
TAMAÑO_IMAGENES_CENTRALES = (int(ANCHO_DE_VIDEO * 0.42), int(ALTO_DE_VIDEO * 0.18))
ALTURA_TEXTO = 140
log_ensamblador = getLogger("ensamblador")

def normalizar_imagen(ruta_img, carpeta_temporal):

    nombre_temp = f"{ruta_img.parent.name}_{ruta_img.stem}.png"
    nueva_ruta = carpeta_temporal / nombre_temp
    
    with Image.open(ruta_img) as imagen:
        imagen.load()
        imagen.convert("RGBA").save(nueva_ruta, "PNG")
        
    return nueva_ruta


def organizar_rutas(memes, fondo, like, comentarios, musica, ruta_raiz):
    carpeta_temporal = ruta_raiz / "archivos_temporales"
    carpeta_temporal.mkdir(parents = True, exist_ok = True)

    rutas = {
        "fondo": str(normalizar_imagen(fondo, carpeta_temporal)),
        "like": str(normalizar_imagen(like, carpeta_temporal)),
        "meme1": str(normalizar_imagen(memes[0], carpeta_temporal)),
        "meme2": str(normalizar_imagen(memes[1], carpeta_temporal)),
        "comentario": str(normalizar_imagen(comentarios, carpeta_temporal)),
        "musica": str(musica),
        "fuente": str(ruta_raiz / "fuentes" / "Anton" / "Anton-Regular.ttf").replace("\\", "/").replace(":", r"\:"),
        "ruta_raiz": str(ruta_raiz)
    }
    
    return rutas, carpeta_temporal

def ubicacion_de_imagenes():
    altura_imagenes = int(TAMAÑO_MEME_SUPERIOR_INFERIOR[1] * 2 + TAMAÑO_IMAGENES_CENTRALES[1] + ALTURA_TEXTO * 2)

    margen = int((ALTO_DE_VIDEO - altura_imagenes) / 2)

    altura_meme_1_2 = TAMAÑO_MEME_SUPERIOR_INFERIOR[1]
    y_meme1 = margen

    texto1_y = int(margen + altura_meme_1_2 + 45)

    altura_centrales = TAMAÑO_IMAGENES_CENTRALES[1]
    y_central = int(margen + altura_meme_1_2 + ALTURA_TEXTO - 20)

    texto2_y = int(margen + altura_meme_1_2 + ALTURA_TEXTO + altura_centrales + 45)

    y_meme2 = int(margen + altura_meme_1_2 + ALTURA_TEXTO * 2 + altura_centrales - 20)

    ubicaciones_img = {
        "meme1": y_meme1,
        "texto1": texto1_y,
        "central": y_central,
        "texto2": texto2_y,
        "meme2": y_meme2
    }

    return ubicaciones_img

def ensamblar_estructura_short(rutas, ubicaciones_img):
    texto1 = "MEMES PARA TODOS/AS"
    texto2 = "LIKE Y SUSCRIBETE"

    #recordatorio, se unen solos por la falta de comas (concatenacion implicita, buscar una forma mejor luego si la hay)
    #Ignorar este comentario. Solo es un recordatorio :3.

    estructura_short = (
        f"[0:v]scale={ANCHO_DE_VIDEO}:{ALTO_DE_VIDEO}[bg];"
        f"[1:v]scale={TAMAÑO_MEME_SUPERIOR_INFERIOR[0]}:{TAMAÑO_MEME_SUPERIOR_INFERIOR[1]}[meme1];"
        f"[2:v]scale={TAMAÑO_MEME_SUPERIOR_INFERIOR[0]}:{TAMAÑO_MEME_SUPERIOR_INFERIOR[1]}[meme2];"
        f"[3:v]scale={TAMAÑO_IMAGENES_CENTRALES[0]}:{TAMAÑO_IMAGENES_CENTRALES[1]}[provocar_like];"
        f"[4:v]scale={TAMAÑO_IMAGENES_CENTRALES[0]}:{TAMAÑO_IMAGENES_CENTRALES[1]}[provocar_comentarios];"
        f"[bg][meme1]overlay=x=(W-w)/2:y={ubicaciones_img["meme1"]}[v1];"
        f"[v1][provocar_like]overlay=x=(W/2)-w:y={ubicaciones_img["central"]}[v2];"
        f"[v2][provocar_comentarios]overlay=x=(W/2):y={ubicaciones_img["central"]}[v3];"
        f"[v3][meme2]overlay=x=(W-w)/2:y={ubicaciones_img["meme2"]}[v4];"
        f"[v4]drawtext=text='{texto1}':fontfile='{rutas["fuente"]}':fontsize=55:fontcolor=#ff66cc:borderw=3:bordercolor=#ff00aa:x=(w-text_w)/2:y={ubicaciones_img['texto1']}[v5];"
        f"[v5]drawtext=text='{texto2}':fontfile='{rutas["fuente"]}':fontsize=55:fontcolor=#ff66cc:borderw=3:bordercolor=#ff00aa:x=(w-text_w)/2:y={ubicaciones_img['texto2']}[outv]"
    )

    return estructura_short

def ensamblar_short(rutas, estructura_short, ruta_raiz):
    ubicacion_shorts = ruta_raiz / "output"
    ubicacion_shorts.mkdir(parents = True, exist_ok = True)
    contador = len(list([n for n in ubicacion_shorts.iterdir() if n.is_file() and not n.name.startswith('.')]))
    nombre = f"short_{contador + 1:03d}.mp4"
    ruta_short = ubicacion_shorts / nombre

    comando = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", rutas["fondo"],       
        "-loop", "1", "-i", rutas["meme1"],      
        "-loop", "1", "-i", rutas["meme2"],       
        "-loop", "1", "-i", rutas["like"],        
        "-loop", "1", "-i", rutas["comentario"],
        "-i", rutas["musica"],                    
        "-filter_complex", estructura_short,
        "-map", "[outv]",
        "-map", "5:a",
        "-t", str(DURACION_DEL_SHORT),
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k",
        str(ruta_short)
    ]
    
    try:
        subprocess.run(comando, check=True)
    except Exception as error_ensa_short:
        log_ensamblador.error(f"Ocurrio un error al ejecutar el ensamblaje con FFMPEG: {error_ensa_short}")
        exit()

    return ruta_short

def ensamblador_short(memes, musica,fondo, like, comentarios, ruta_raiz):
    rutas, carpeta_temporal = organizar_rutas(memes, fondo, like, comentarios, musica, ruta_raiz)

    ubicaciones_img = ubicacion_de_imagenes()
    
    estructura_short = ensamblar_estructura_short(rutas, ubicaciones_img)

    ruta_short = ensamblar_short(rutas, estructura_short, ruta_raiz)

    shutil.rmtree(carpeta_temporal)

    return ruta_short

