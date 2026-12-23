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

import tempfile
from moviepy import ImageClip, AudioFileClip, CompositeVideoClip, TextClip

ANCHO_DE_VIDEO = 1080
ALTO_DE_VIDEO = 1920
DURACION_DEL_SHORT = 15
TAMAÑO_MEME_SUPERIOR_INFERIOR = (int(ANCHO_DE_VIDEO * 0.85), int(ALTO_DE_VIDEO * 0.30))
TAMAÑO_MEMES_CENTRALES = (int(ANCHO_DE_VIDEO * 0.42), int(ALTO_DE_VIDEO * 0.18))
MARGEN_ALTURA = int(ALTO_DE_VIDEO * 0.03)

def size_de_imagenes(memes, fondo, like, comentarios):
    
    imagen_fondo = ImageClip(str(fondo)).with_duration(DURACION_DEL_SHORT)

    imagen_memes = [ImageClip(str(i)).with_duration(DURACION_DEL_SHORT) for i in memes]

    datos = [like, comentarios]
    imagenes = [ImageClip(str(n)).with_duration(DURACION_DEL_SHORT) for n in datos]
    
    imagen_fondo = imagen_fondo.resized((ANCHO_DE_VIDEO, ALTO_DE_VIDEO))

    imagen_memes = [k.resized(TAMAÑO_MEME_SUPERIOR_INFERIOR) for k in imagen_memes]

    imagenes = [l.resized(TAMAÑO_MEMES_CENTRALES) for l in imagenes]

    return imagenes, imagen_fondo, imagen_memes

def textos_short_creacion_ubicacion(ruta_raiz):
    texto1 = TextClip(
        text="\nMEMES PARA TODOS/AS\n",
        font_size=70,
        font= str(ruta_raiz / "fuentes" / "Anton" / "Anton-Regular.ttf"),
        color="#ff66cc",
        stroke_color="#ff00aa",
        stroke_width=3,
        bg_color= (0, 0, 0, 0),
    ).with_duration(DURACION_DEL_SHORT)

    texto2 = TextClip(
        text="\nLIKE Y SUSCRIBETE\n",
        font_size=70,
        font= str(ruta_raiz / "fuentes" / "Anton" / "Anton-Regular.ttf"),
        color="#ff66cc",
        stroke_color="#ff00aa",
        stroke_width=3,
        bg_color= (0, 0, 0, 0),
    ).with_duration(DURACION_DEL_SHORT)

    return texto1, texto2

def ubicacion_de_imagenes(imagenes, imagen_memes, texto1, texto2):
    altura_imagenes = int(imagen_memes[0].h + imagen_memes[1].h + imagenes[0].h + texto1.h + texto2.h)
    margen = int((ALTO_DE_VIDEO - altura_imagenes) / 2)
    altura_meme_1_2 = imagen_memes[0].h
    y_meme1 = margen
    x_meme1_2 = int((ANCHO_DE_VIDEO - imagen_memes[0].w) / 2)

    texto1_y = int(margen + altura_meme_1_2)
    texto1_y = int(texto1_y - 70)
    texto1_x = int((ANCHO_DE_VIDEO - texto1.w) / 2)

    altura_centrales = imagenes[0].h
    y_central = int(margen + altura_meme_1_2 + texto1.h - 20)
    x_central1 = int((ANCHO_DE_VIDEO - (imagenes[0].w * 2)) / 2)
    x_central2 = int(x_central1 + imagenes[0].w)

    texto2_y = int(margen + altura_meme_1_2 + texto1.h + altura_centrales)
    texto2_y = int(texto2_y - 70)
    texto2_x = int((ANCHO_DE_VIDEO - texto2.w) / 2)

    y_meme2 = int(margen + altura_meme_1_2 + texto1.h + altura_centrales + texto2.h - 20)
       
    imagen_memes[0] = imagen_memes[0].with_position((x_meme1_2, y_meme1))
    imagen_memes[1] = imagen_memes[1].with_position((x_meme1_2, y_meme2))

    texto1 = texto1.with_position((texto1_x, texto1_y))
    texto2 = texto2.with_position((texto2_x, texto2_y))

    imagenes[0] = imagenes[0].with_position((x_central1, y_central))
    imagenes[1] = imagenes[1].with_position((x_central2, y_central))

    return imagenes, imagen_memes, texto1, texto2

def ensamblar_short(imagenes, imagen_fondo, imagen_memes, texto1, texto2, musica, ruta_raiz):

    musica = AudioFileClip(str(musica)).with_duration(DURACION_DEL_SHORT)

    ubicacion_shorts = ruta_raiz / "output"
    contador = len(list([n for n in ubicacion_shorts.iterdir() if n.is_file() and not n.name.startswith('.')]))
    nombre = f"short_{contador + 1:03d}.mp4"

    short = CompositeVideoClip([imagen_fondo, imagen_memes[0], imagenes[0], imagenes[1], imagen_memes[1], texto1, texto2]).with_audio(musica)

    short.write_videofile(str(ubicacion_shorts / nombre), fps = 30, temp_audiofile_path = tempfile.gettempdir())

    cerrar = [imagen_fondo, texto1, texto2, musica] + imagenes + imagen_memes

    for n in cerrar:
        n.close()

    ruta_short = ubicacion_shorts / nombre

    return ruta_short

def ensamblador_short(memes, musica,fondo, like, comentarios, ruta_raiz):
    imagenes, imagen_fondo, imagen_memes = size_de_imagenes(memes, fondo, like, comentarios)

    texto1, texto2 = textos_short_creacion_ubicacion(ruta_raiz)

    imagenes, imagen_memes, texto1, texto2 = ubicacion_de_imagenes(imagenes, imagen_memes, texto1, texto2)
    
    ruta_short = ensamblar_short(imagenes, imagen_fondo, imagen_memes, texto1, texto2, musica, ruta_raiz)

    return ruta_short

