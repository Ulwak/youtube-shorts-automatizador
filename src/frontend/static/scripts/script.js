/*
 * Copyright 2026 Ulises Lazzarini
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

let empezar_puntitos

function iniciar_puntitos(encabezado_puntitos){
    let contador = 0
    empezar_puntitos = setInterval(() => {
        contador = (contador + 1) % 5
        encabezado_puntitos.innerText = "Procesando" + ".".repeat(contador)}, 1000)
}

function detener_puntitos() {
    clearInterval(empezar_puntitos)
    h2_puntitos.innerText = ""
}

async function enviar_y_recibir_datos() {
    const h2_informacion = document.getElementById("encabezado_puntitos")
    h2_informacion.innerText = ""
    const input_shorts = document.getElementById("cantidad_shorts")
    const input_api_key = document.getElementById("api_key_gemini")

    const respaldar_db = document.querySelector("input[name='opcion_respaldo_db']:checked")
    const reutilizar_memes = document.querySelector("input[name='opcion_reutilizar_memes']:checked")
    const pub_yt = document.querySelector("input[name='opcion_publicar_yt']:checked")
    const pub_fb = document.querySelector("input[name='opcion_publicar_fb']:checked")
    const pub_ig = document.querySelector("input[name='opcion_publicar_ig']:checked")
    const pub_tt = document.querySelector("input[name='opcion_publicar_tt']:checked")
    const api_key = input_api_key.value
    const cantidad_shorts = input_shorts.valueAsNumber
    
    if (!respaldar_db) {
        h2_informacion.innerText = "Falta aclarar si se tiene permitido respaldar la base de datos"
        return
    }

    if (!reutilizar_memes) {
        h2_informacion.innerText = "Falta aclarar si se tiene permitido reutilizar memes"
        return
    }

    if (!pub_yt) {
        h2_informacion.innerText = "Falta aclarar si se debe publicar en Youtube"
        return
    }

    if (!pub_fb) {
        h2_informacion.innerText = "Falta aclarar si se debe publicar en Facebook"
        return
    }

    if (!pub_ig) {
        h2_informacion.innerText = "Falta aclarar si se debe publicar en Instagram"
        return
    }

    if (!pub_tt) {
        h2_informacion.innerText = "Falta aclarar si se debe publicar en Tik Tok"
        return
    }

    if (!(api_key.trim())) {
        h2_informacion.innerText = "Falta introducir la API KEY de GEMINI"
        return
    }

    if (cantidad_shorts <= 0) {
        h2_informacion.innerText = "La cantidad de shorts debe ser igual o mayor a 1."
        return
    } 
    
    if (!cantidad_shorts) {
        h2_informacion.innerText = "Falta introducir la cantidad de shorts a crear"
        return
    }

    iniciar_puntitos(h2_informacion)
    input_shorts.disabled = true

    const datos = {
        "respaldar_db": respaldar_db.value,
        "reutilizar_memes": reutilizar_memes.value,
        "pub_yt": pub_yt.value,
        "pub_fb": pub_fb.value,
        "pub_ig": pub_ig.value,
        "pub_tt": pub_tt.value,
        "cantidad_shorts": cantidad_shorts,
        "api_key_gemini": api_key
    }

    try{
        const respuesta = await fetch("http://localhost:8080/ensamblar-short", {
        method: "POST",
        headers: {
        "Content-Type": "application/json" 
        },
        body: JSON.stringify(datos)
        });
        const resultado = await respuesta.json()

        h2_informacion.innerText = resultado.respuesta
    } catch (error) {
        h2_informacion.innerText = "Hubo un error con el servidor. Vuelva a intentar la creacion del short."
    } finally {
        input_shorts.disabled = false
        detener_puntitos()
    }
}
