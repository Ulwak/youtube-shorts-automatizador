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

from time import perf_counter
tiempo_inicial = perf_counter()
from memory_profiler import memory_usage
import datetime
import sys
from pathlib import Path
from Base.edicion_seleccion.selector import seleccionador_archivos
from Base.edicion_seleccion.ensamblador import ensamblador_short
from DB.actualizador_db import actualizar_archivos, verificar_ultima_fecha_modificacion, comparar_fechas_de_modificacion
from api_memes_google.descargador_y_verificador_memes import descargador_verificador, obtener_memes_ya_almacenados
from DB.verificadores_creador_sql import iniciar_db, obtener_memes, obtener_archivos, actualizar_db, registrar_shorts, obtener_horario, obtener_horarios_carpetas, actualizador_archivos_db, registrador_revisiones, obtener_todos_registros_db, eliminador_registros_antiguos, verificar_si_hay_respaldos, respaldar
from Base.subida.subidor import subir_short
from Base.logs.log import crear_logs

def main(logs, ruta_raiz, desde_web, datos):
    try:
        iniciar_db(ruta_raiz)
        logs["database"].info("Base de datos inicializada correctamente")
        logs["ejecucion"].info("Base de datos inicializada correctamente")
        respaldo = verificar_si_hay_respaldos(ruta_raiz)
        if respaldo is not None:
            ultimo_respaldo = datetime.datetime.fromisoformat(respaldo)
            fecha_actual = datetime.datetime.now()
            diferencia = (fecha_actual - ultimo_respaldo).days
            if diferencia >= 1:
                while True:
                    if not desde_web:
                        decision = input(f"Han pasado {diferencia} dias desde el ultimo respaldo de la base de datos, ¿Desea realizar un respaldo ahora? (Si / No): ").lower()
                    else:
                        decision = datos[0]
                    if decision not in ["si", "no"]:
                        print("Ingrese una opcion valida (Si / No)")
                    elif decision == "si":
                            respaldar(ruta_raiz)
                            break
                    else:
                        print("Omitiendo el respaldo por decision del usuario")
                        logs["database"].warning(f"El ultimo respaldo de la DB fue hace {diferencia} dias")
                        break
        else:
            while True:
                if not desde_web:
                    decision = input("No se encontraron respaldos de la Base de Datos, ¿Desea realizar un respaldo ahora? (Si / No): ").lower()
                else:
                    decision = datos[0]
                if decision not in ["si", "no"]:
                    print("Ingrese una opcion valida (Si / No)")
                elif decision == "si":
                    respaldar(ruta_raiz)
                    break
                else:
                    print("Omitiendo el respaldo por peticion del usuario.")
                    logs["database"].warning("No existe un respaldo para la DB")
                    break
                
    except Exception as error_bd:
        logs["database"].exception(f"Ocurrio un error con la base de datos: {error_bd}")
        exit()

    tablas = ["musica", "comentarios", "fondos", "likes"]
    print("Actualizando datos de la DB")
    for tabla in tablas:
        ultima_modificacion = verificar_ultima_fecha_modificacion(tabla, obtener_horarios_carpetas, ruta_raiz)
        if ultima_modificacion is None:
            actualizar_archivos(tabla, actualizador_archivos_db, registrador_revisiones, obtener_todos_registros_db, eliminador_registros_antiguos, ruta_raiz)
        else:
            continuar = comparar_fechas_de_modificacion(ultima_modificacion, tabla, ruta_raiz)
            if continuar:
                actualizar_archivos(tabla, actualizador_archivos_db, registrador_revisiones, obtener_todos_registros_db, eliminador_registros_antiguos, ruta_raiz)
            
    SHORTS_SUBIDOS = 0
    
    while True:
        try:
            if not desde_web:
                cantidad_shorts = int(input("Ingrese la cantidad de shorts que usted desea crear (mayor o igual a 1): "))
            else:
                cantidad_shorts = datos[7]
            if cantidad_shorts >= 1:
                logs["ejecucion"].info(f"Cantidad de shorts requerida y validada (cantidad: {cantidad_shorts})")
                break
        except ValueError:
            print("Ingrese un numero entero para continuar")
            logs["inputs_usuario"].warning("El usuario ingreso un numero el cual no es entero")
    try:
        descargador_verificador(cantidad_shorts, ruta_raiz, desde_web, datos)
        logs["ejecucion"].info("Descarga de memes realizada con exito")
    except Exception as error_red:
        logs["red"].exception(f"Ocurrio un error de red: {error_red}")
        stock = obtener_memes_ya_almacenados(ruta_raiz)
        if any(cantidad < (cantidad_shorts * 2) for cantidad in stock.values()):
            print("Se detecto que en las carpetas no hay la cantidad minima de memes. ¿Desea continuar? (Por cada short se utilizaran 2 memes, si una carpeta tiene menos que la cantidad de shorts * 2 el programa movera los memes usados correspondientes a esa categoria a la carpeta de disponibles para asegurar el funcionamiento aunque esto podria implicar la repeticion de memes.)")
            if not desde_web:
                continuar = input("¿Desea continuar la ejecucion? (Ingrese 'Y' para continuar o ingrese cualquier letra / numero para detener la ejecucion y rellenar manualmente las carpetas con memes o ejecutar el programa nuevamente para intentar rellenar las carpetas mediante la API) ").lower()
            else:
                continuar = datos[1]
            if continuar not in ["y", "yes", "si", "sí"]:
                logs["ejecucion"].info("Finaliza la ejecucion por fallo de red y falta de memes")
                exit()

    for _ in range(cantidad_shorts):
        memes, elementos, carpeta = seleccionador_archivos(obtener_memes, obtener_archivos, ruta_raiz)
        logs["ejecucion"].info("Se seleccionaron los memes para el short")
        ruta_short = ensamblador_short(memes, elementos[0], elementos[1], elementos[2], elementos[3], ruta_raiz)
        logs["ejecucion"].info("Se ensamblo el short")
        id_short = subir_short(ruta_short, carpeta.name, registrar_shorts, obtener_horario, ruta_raiz, datos)
        logs["ejecucion"].info("Se subio el short")
        if id_short is None:
            print("No se movieron los archivos")
        else:
            fecha = datetime.date.today().isoformat()
            for elemento in elementos:
                actualizar_db(elemento.parent.name, str(elemento), fecha, ruta_raiz)
            for n in memes:
                actualizar_db(n.parent.parent.name, str(n), fecha, ruta_raiz)
            print(f"youtube.com/shorts/{id_short}")
            SHORTS_SUBIDOS = SHORTS_SUBIDOS + 1
            print(f"Shorts ya subidos: {SHORTS_SUBIDOS}")
    logs["ejecucion"].info("Finalizacion de la ejecucion del programa")
    tiempo_total = perf_counter() - tiempo_inicial
    logs["duracion"].info(f"Duracion total de la ejecucion: {tiempo_total}")
    return cantidad_shorts

def capturar_datos(logs):
    datos = []
    try:
        desde_web = sys.argv[1]
        for veces in range(8):
            dato = input("")
            if veces == 7:
                dato = int(dato)
            datos.append(dato)
        logs["ejecucion"].info("La ejecucion comenzo desde el navegador web.")
        return desde_web, datos
    except:
        logs["ejecucion"].info("La ejecucion comenzo desde el script de armador.py")
        desde_web = False
        return desde_web, None

if __name__ == "__main__":
        ruta_raiz = Path(__file__).parent.parent.parent
        logs = crear_logs(ruta_raiz)

        desde_web, datos = capturar_datos(logs)

        if not desde_web:
            uso_ram, cantidad_shorts = memory_usage((main, (logs, ruta_raiz, desde_web, datos, )), include_children=True, retval=True)
        
            promedio_ram = round(sum(uso_ram) / len(uso_ram))
            pico_maximo = round(max(uso_ram))

            logs["recursos"].info(f"El uso promedio de RAM fue de: {promedio_ram} MB. El pico maximo fue de: {pico_maximo} MB. Ejecucion realizada directamente sobre armador.py. Cantidad de shorts: {cantidad_shorts}")
        else:
            main(logs, ruta_raiz, desde_web, datos)
        