# Youtube-Shorts-Automatizador

Un proyecto que permite la subida de videos a Youtube Shorts y en un futuro a diversas plataformas como Instagram, Facebook, etc. LAS OPCIONES DE FACEBOOK, INSTAGRAM Y TIK TOK NO SON FUNCIONALES ACTUALMENTE.

# Indice:
1. ¿Qué es un Automatizador de Shorts?
2. ¿Cual es la estructura del proyecto y qué hace cada modulo de codigo?
3. ¿Cómo funciona el Automatizador de Shorts?
4. ¿Cómo lo bajo a mi Visual Studio Code?
5. ¿Qué necesito para hacerlo funcionar?
6. ¿Cómo lo hago funcionar?
7. ¿Qué cosas se pueden cambiar a gusto del usuario?
8. ¿Cómo configuro un entorno ".venv" para evitar que las librerias se instalen globalmente en mi dispositivo?

## 1. ¿Qué es un Automatizador de Shorts?
Un automatizador de shorts es un programa encargado de seleccionar imagenes, fondos, musica y textos para ensamblarlos y publicarlos en un canal de Youtube, Tik-Tok, o Instagram (En este caso unicamente abarca Youtube) en formato de Short o Reel de manera Automatizada para que el usuario no necesite realizar la edicion y publicacion manualmente. (Ejemplo del automatizador puesto en practica en un canal: "https://www.youtube.com/@Ulwak-0")

## 2. ¿Cual es la estructura del proyecto y qué hace cada modulo de codigo?

```youtube-shorts-automatizador/
├── comentarios/ #Almacena las imagenes para provocar comentarios.
│
├── database/ #Almacena la base de datos y su estructura de tablas e indices.
│   ├── registro.db #La base de datos principal.
│   └── registro.sql #La estructura de la base de datos.
│
├── fondos/ #Almacena los fondos para los videos.
│
├── fuentes/ #Almacena la fuente utilizada para los textos del video.
│   └── Anton/ #Almacena los archivos de esa fuente.
│       ├── Anton-Regular.ttf #Fuente utilizada para los videos.
│       └── OFL.txt #Licencia de la fuente.
│
├── likes/ #Almacena las imagenes para que la gente deje like en los videos.
│
├── logs/ #Almacena los registros del programa con sus diferentes eventos.
│
├── memes/ #Almacena los memes a utilizar en los videos.
│   └── varios/ #Permite categorizar los memes en diferentes carpetas.
│
├── metadata/ #Almacena la metadata que se utilizara par subir el video.
│   └── metadata.json #Archivo de metadata (Titulos, descripciones, etc)
│
├── musica/ #Almacena la musica a utilizar en los videos.
│
├── output/ #Almacena el resultado luego de ensamblar el video.
│
├── Respaldo-DB/ #Almacena un respaldo de la DB por si es necesario restaurarla
│   └── respaldo.db #Respaldo de la DB.
│
├── src/ #Almacena todo el codigo del programa.
│   ├── backend/ #Almacena el codigo encargado de la logica.
│   │   ├── api_memes_google/ #Almacena el codigo de las conexiones con Gemini.
│   │   │   ├── descargador_y_verificador_memes.py #Encargado de procesar la descarga de memes
│   │   │   └── verificador_categoria_google.py
│   │   │
│   │   ├── Base/ #Encargado de toda la logica de ensamblado, seleccion, eventos y subida del video.
│   │   │   ├── edicion_seleccion/ #Almacena la logica para seleccionar las imagenes y ensamblar el video.
│   │   │   │   ├── ensamblador.py #Encargado del ensamblaje del video.
│   │   │   │   └── selector.py #Encargado de seleccionar las imagenes a utilizar para la edicion.
│   │   │   │
│   │   │   ├── logs/ #Almacena el codigo encargado de los registros del programa.
│   │   │   │   └── log.py #Encargado de crear los logs del programa.
│   │   │   │
│   │   │   └── subida/ #Almacena el codigo encargado de la subida del video.
│   │   │       ├── credenciales.json #Diccionario con los datos que permiten el acceso a la cuenta del usuario en youtube para subir el video.
│   │   │       ├── subidor.py #Encargado de la logica de subida del video y gestion de credenciales.
│   │   │       └── token.json #Diccionario con el token de acceso del usuario.
│   │   │
│   │   ├── DB/ #Almacena el codigo relacionado a la actualizacion de la DB y las operaciones realizadas en la misma.
│   │   │   ├── actualizador_db.py #Se encarga de actualizar la DB para mantener coherencia entre los registros de la DB y los archivos en las carpetas.
│   │   │   └── verificadores_creador_sql.py #Almacena todas las operaciones disponibles relacionadas con la DB.
│   │   │
│   │   └── armador.py #Encargado de gestionar toda la logica del backend.
│   │   
│   ├── frontend/ #Diseño de la pagina y su logica de botones.
│   │   ├── static/ #Almacena el codigo de JS (JavaScript), HTML (HyperText Markup Language) y CSS (Cascading Style Sheets) de la pagina.
│   │   │   ├── scripts/ #Almacena el codigo de JS para el correcto funcionamiento de la pagina.
│   │   │   │   └── script.js #Codigo de JavaScript para botones y envio de datos.
│   │   │   │
│   │   │   └── styles/ #Almacena el codigo de CSS para darle diseño a la pagina (colores, animaciones, etc).
│   │   │       └── style.css
│   │   │   
│   │   └── templates/ #Almacena el codigo HTML que contiene la estructura de la pagina.
│   │       └── index.html #Codigo HTML para definir la estructura que mantendra la pagina web.
│   │
│   └── coordinador.py #Encargado de coordinar el Backend con el Frontend mediante FlaskAPI.
│
├── .env.example #Archivo que debe ser renombrado a ".env" y donde se debera colocar la API KEY de Gemini.
├── .gitignore #Utilizado para ignorar carpetas o datos sensibles y evitar su subida a github.
├── LICENSE #Contiene la licencia del proyecto.
├── README.md #El documento explicativo con toda la informacion disponible del proyecto.
└── requirements.txt #Archivo utilizado para la instalacion de las librerias necesarias del proyecto.
```

## 3. ¿Cómo funciona el Automatizador de Shorts?
El automatizador de shorts funciona descargando memes mediante varios workers desde una API publica llamada Meme-API creada por D3vd. De esta manera el programa obtiene los memes y posteriormente los somete a un filtro simple para evitar repetidos. El filtro consiste en tres etapas:

> ### Etapa 1:
> > Se obtiene el nombre del archivo del meme y se comprueba si el nombre ya existe en una base de datos sqlite3 (esta base de datos se crea al ejecutar armador.py por primera vez). Si el nombre ya existe simplemente se descarta el meme y se prosigue a analizar el siguiente. En caso de que el nombre no exista se avanza a la etapa 2.

> ### Etapa 2:
> > Se procede a descargar a la memoria RAM la imagen del meme (de esta manera se evita descargarla a el disco duro) y posteriormente se le extrae su Phash (El pHash permite identificar imagenes aunque hayan sido comprimidas o redimensionadas permitiendo asi evitar repetidos aunque se le haya cambiado el nombre). Acto seguido se realiza una comprobacion rapida en la base de datos para examinar si el pHash correspondiente a esa imagen ya fue registrado. Si ya fue registrado es descartado en caso contrario se avanza a la etapa 3.

> ### Etapa 3:
> > Al comprobar que la imagen nunca antes fue utilizada, se le realiza una codificacion en base64 para obtener una cadena de texto la cual sera enviada junto a un prompt a gemini (la IA de google). En el prompt se le aclara a Gemini que debe responder con el nombre de una de las carpetas del usuario ubicadas en "...memes/". Si la categoria del meme no corresponde a ningun nombre de las carpetas existentes se le pide que responda "varios" para poder almacenar el meme en una carpeta que junte a aquellos que no tengan una categoria especifica. Ademas se le pide especificamente que si el contenido posee contenido sexual o insinuante responda con "descartado". En este caso el automatizador era para un canal de memes en español asi que los subreddits desde donde se extraen los memes son de memes en español. Tambien debido a esto se le agrego un filtro extra en el prompt el cual es que si el meme esta en ingles responda con "descartado". Finalmente si Gemini responde con "varios" o alguno de los nombres de las carpetas del usuario se procede a realizar el registro en la base de datos con el nombre, el pHash, la categoria y posteriormente el guardado de la imagen en la carpeta correspondiente en el disco duro. Si Gemini respondio "Descartado" el meme es ignorado y se repite el proceso en bucle.

### ¿Cuando sucede el filtro?
> Este filtro sucede dentro de un bucle el cual se rompera unicamente cuando el usuario tenga suficientes memes en cada carpeta para cubrir la cantidad de shorts que solicito (por cada short se utilizan 2 memes), puede llegar a pasar que el usuario ya tenga la cantidad de memes necesarios y simplemente el bucle sea ignorado. Esto debido a que en el peor de los escenarios puede llegar a pasar que una unica carpeta sea la seleccionada al azar en todos los intentos siendo necesario por esto que todas las carpetas tengan para cumplir con la cantidad minima para los shorts solicitados.

### ¿Que sucede si el usuario no tiene conexion a internet?
> En caso de que el usuario no tenga conexion a internet se realizara un conteo rapido de los memes en sus carpetas y se le avisara de si tiene suficientes para continuar o si no le alcanzan para cubrir el peor de los escenarios (el cual seria de que se repita la misma carpeta siempre). Se le preguntara al usuario si quiere proseguir o si quiere detenerse a rellenar las carpetas. Esto sucede debido a que en caso de que el usuario permita la reutilizacion cuando el programa seleccione una carpeta vacia de memes el mismo enviara una consulta SQL para colocar el estado de todos los memes en "no usados" en la base de datos (convirtiendo su estado de 1 a 0 en la base de datos) para poder seguir con el funcionamiento del programa mediante el reciclaje de memes ya utilizados. En caso de que luego de esto los memes no sean suficientes se le solicitara al usuario rellenar cada carpeta con la cantidad minima de memes para asegurar su funcionamiento. Lo mismo sucedera con la carpeta de musica, likes, fondos y comentarios aunque en el caso de estos sera necesario rellenarlos con minimo 1 archivo de su tipo manualmente (En un futuro se incluira un autorrellenado para evitar trabajo manual).

### ¿Como selecciona el programa las diferentes imagenes?
> Finalmente, el programa envia una consulta SQL para extraer la ruta de dos memes de una categoria al azar que no hayan sido utilizados, una musica aleatoria , un fondo aleatorio, una imagen para generar comentarios aleatoria y una imagen para generar likes aleatoria. Posteriormente le pasara estos archivos a ensamblador.py el cual sera el encargado de ajustarlos y ensamblar el video para su posterior subida mediante FFMPEG (Antiguamente utilizaba Moviepy pero FFMPEG es mucho mas veloz y utiliza menor cantidad de recursos).

### ¿Que sucede al terminar de ensamblar el video?
> Cuando ensamblador.py termina de armar el video el mismo es enviado a subidor.py el cual se encarga de consultar a la base de datos sobre el horario de subida del ultimo video en su respectiva plataforma para determinar a que hora debera programar el video siguiente (Por defecto se suben con 6 horas de diferencias entre ellos). En caso de que en la base de datos no haya ningun registro, obtendra la hora y fecha del dispositivo para posteriormente calcular la proxima hora de subida. Luego de ese proceso se preparan los metadatos que requiere la API de Youtube para la subida del short (titulo, descipcion, hashtags, etc) y finalmente el video es subido al canal del usuario programado para alguno de los siguientes horarios: 05:45, 11:45, 17:45 y 23:45. Luego muestra un mensaje en pantalla indicando que la carga fue exitosa y registra en la base de datos el ID del short, el titulo con el que fue subido, su fecha de creacion y la fecha en la que se hara publico.

### ¿Que sucede al finalizar la subida del video?
> Finalmente armador.py se encarga de actualizar el estado de los memes, imagen para causar comentarios, imagen para pedir likes, la musica y el fondo a "usado" en la base de datos (Esto alterando la columna estado: 1 = Usado, 0 = Sin usar).

## 4. ¿Cómo lo bajo y adapto a mi Visual Studio Code?
Para poder traer la estructura del proyecto y preparar el entorno usted debera tener instalado Git en su sistema (Si no lo tiene vea el punto 9). Luego de esto debera abrir Visual Studio Code en una carpeta de su preferencia, abrir una terminal y ejecutar el siguiente comando:

```bash
git clone https://github.com/Ulwak/youtube-shorts-automatizador.git
```

Luego de ejecutar el comando Git se encargara de descargar la estructura de carpetas del proyecto. Para ingresar a la carpeta raiz del proyecto usted debera ejecutar el siguiente comando:

```bash
cd youtube-shorts-automatizador
```

Una vez dentro de la carpeta raiz del proyecto debera renombrar el archivo de variables de entorno ".env.example" a ".env" (para permitir que el programa lo identifique correctamente).  

Posteriormente puede crear carpetas para que los memes sean categorizados en diferentes tipos. Un ejemplo de esto es la carpeta "varios" donde iran a parar los memes que Gemini no le encuentre una categoria especifica. Usted puede crear otras carpetas para clasificar tales como "Videojuegos", "Cocina", etc.

Posteriormente debera comprobar que el archivo metadata.json contenga una categoria para cada carpeta que haya creado. Para agregar los nuevos metadatos de una nueva categoria debera utilizar la estructura que ya contiene de ejemplo para la carpeta de "Varios".

Finalmente debera realizar la instalacion de las librerias y, de ser necesario, la instalacion de FFMPEG necesarias para poder utilizar el proyecto sin que se produzcan errores (Es recomendable configurar primero el entorno .venv de Python como se indica en el paso 8) mediante el uso del siguiente comando:

```bash
pip install -r requirements.txt
```

Pip se encargara de descargar todas las librerias necesarias para el proyecto automaticamente mediante la lista "requirements.txt".

### ¿Que sucede si el dispositivo no tiene instalado FFMPEG?
> Si el dispositivo no tiene instalado FFMPEG usted debera abrir una terminal de CMD o PowerShell en la cual ejecutara el siguiente comando para instalarlo y poder utilizarlo posteriormente:

> ```bash
> winget install Gyan.FFmpeg
> ```

> Al finalizar la instalacion se podra proseguir con el resto de pasos para la utilizacion del programa.

## 5. ¿Qué necesito para hacerlo funcionar?
Para que el programa funcione se deben considerar diferentes aspectos:

### ¿Que carpetas debo rellenar y con que cantidades? 
> Para preparar el programa debera primero que todo rellenar con un minimo de 1 imagen en comentarios, likes, fondos y musica (El minimo es 1 aunque se recomienda que sea mas de 1 para permitir variedad al momento de crear los videos).

### ¿Como obtengo las API KEY de Gemini?

> #### Paso 1:

> > Para obtener sus API KEY de Gemini primero que todo debera acceder a "https://aistudio.google.com/welcome" (Servicio de google desde el cual se deben crear las API KEY necesarias para utilizar Gemini), presionar el boton central que dice "Get Started" o "Comenzar" en caso de estar utilizando la pagina traducida y finalmente iniciar sesion con su cuenta.

> #### Paso 2:

> > Una vez iniciado sesion debera dirigirse al apartado que dice "Proyectos" y presionar el boton de "Crear nuevo proyecto". Debera completar los datos con un nombre de preferencia (Puede colocarle "Automatizador-Shorts" por ejemplo) y luego debera colocarle un nombre para la clave que Google le otorgara.

> #### Paso 3:

> > Luego en el panel de su proyecto habra una seccion que dira "Claves", al presionar alli ingresara a otro panel en el cual podra ver en la primer columna una serie de letras y numeros aleatorios los cuales seran su API KEY. NO DEBE COMPARTILOS CON NADIE O CON INTERNET BAJO NINGUN CONCEPTO SI QUIERE MANTENER SU SEGURIDAD (esto debido a que las API KEY permiten que usted se identifique ante google para utilizar por ejemplo, un servicio de IA).

> #### Paso 4:

> > Debera copiar esa serie de letras y numeros aleatorios al archivo ".env" en el campo de "GEMINI" dentro de las "" y debera ir a "console.cloud.google.com/cloud-hub" --> "Crear un proyecto" --> IAM Administracion --> IAM --> Otorgar acceso. Al ingresar a ese menu debera rellenar diferentes campos, en entidad colocara el correo electronico del canal donde usted quiera subir los shorts, en rol debera colocar propietario.

## 6. ¿Cómo lo hago funcionar?

Para realizar la primera ejecucion del programa usted debera realizar los siguientes pasos:

### ¿Como ejecuto el programa?

> Primero debera abrir Visual Studio Code en la carpeta raiz del proyecto (Previamente descargada en el paso 4), abrir una terminal e introducir el siguiente comando para ingresar a la carpeta que contiene el codigo:

> ```bash
> cd src
> ```

> En este momento debera decidir si desea ejecutar el programa en crudo (Mediante terminal) o utilizar la pagina web. Para cada caso debera ingresar diferentes comandos en su terminal.

> #### ¿Como utilizo la pagina web?
> > En caso de utilizar la pagina web debera ingresar el siguiente comando:

> > ```bash
> > python coordinador.py
> > ```

> > Posteriormente se ejecutara el programa y abrira una pestaña en su navegador en la cual podra seleccionar las diferentes decisiones a tomar, ingresara su API KEY, la cantidad de shorts y finalmente pulsara el boton de "Crear Short" y debera esperar a que se complete la ejecucion. Al finalizar vera la URL del short ya publicado. 

> #### ¿Como utilizo el script de Python directamente?

> > En caso de utilizar directamente el script de python debera ejecutar los siguientes comandos en su terminal:

> > ```bash
> > cd backend
> > ```

> > Una vez dentro de la carpeta de backend debera ejecutar el script de Python:

> > ```bash
> > python armador.py
> > ```

> > Posteriormente se realizara la ejecucion normal y usted debera ingresar las respuestas a las preguntas que el script solicite en el proceso mediante su terminal.

### ¿Que sucede al ejecutar el programa?
> En ambos tipos de ejecucion el programa realiza su proceso normal y se encargara de renovar credenciales para publicar en la cuenta de Youtube. Puede suceder que abra una ventana del navegador solicitando iniciar sesion, esto permite que el programa registre un token para poder publicar los Shorts. Al iniciar sesion le advertiran que la aplicacion no esta verificada aunque esto es a raiz de que cada persona que quiera usar el codigo debera utilizar un proyecto nuevo. No hay razon de preocupacion debido a que las unicas conexiones que realiza el programa con el exterior son para descargar los memes, verificarlos con Gemini y subir el short a Youtube impidiendo que los datos salgan de su dispositivo. Los Tokens de inicio de sesion tampoco deben compartirse.

### ¿Cual es la cantidad de Shorts recomendada por tanda?
> Se recomienda tandas de entre 5 a 10 shorts por cada ejecucion del programa y para tandas mas grandes de 50 por ej. se recomienda permitir la reutilizacion de imagenes.

## 7. ¿Qué cosas se pueden cambiar a gusto del usuario?

Usted puede modificar las categorias por las que quiere que Gemini clasifique aunque esto puede volver la clasificacion mucho mas tardada. Siempre que añada una carpeta a "memes" debera añadir en metadata.json los datos correspondientes a los memes de esa carpeta como ya esta colocado con "varios". Se debera seguir la misma estructura. Si modifica el programa y consigue una mejora puede colaborar y ayudar a mejorarlo.

## 8. ¿Cómo configuro un entorno ".venv" para evitar que las librerias se instalen globalmente en mi dispositivo?
Para configurar un entorno ".venv" y evitar que las librerias se instalen de manera global en su dispositivo (lo cual no suele ser recomendable a largo plazo) se debe seguir usted debera abrir Visual Studio Code en la carpeta raiz del proyecto mediante "Open Folder" o "Abrir Carpeta" e introducir el siguiente comando en una terminal nueva:

```bash
python -m venv .venv
```

Finalmente para activar el entorno virtual usted debera ejecutar el siguiente comando:

```bash
.venv\Scripts\activate.bat
```

# Modificaciones / Objetivos ya alcanzados:

1. Pasar de depender de carpetas fisicas para el control de si un meme fue usado o no a utilizar por completo una DB que se mantiene sincronizada con los archivos fisicos en las carpetas.
2. Permitir un Backup basico de la DB a una carpeta auxiliar.
3. Migrar de Moviepy a FFMPEG para mayor velocidad y eficiencia en los recursos del dispositivo al momento de ensamblar los videos.

# Modificaciones objetivo en un futuro:

1. Mayor manejo de errores.
2. Mayor sistema de logs.
3. Refactorizar para mantener el codigo mas legible.
4. Mejorar el sistema de Backups para permitir el almacenamiento en la nube y no solo a nivel local. Ampliar las copias a varios backups y no unicamente 1 solo archivo que se reemplaza en cada respaldo.
5. Agregar documentación tanto en Inglés como en Español.
6. Mejorar la pagina web mediante diferentes menus, graficas, analiticas, etc.

# Consumo de memoria RAM en ejecucion (En base a 4 ejecuciones de prueba realizadas):

## Consumo al producir 1 video:
> Ejecucion realizada desde `COORDINADOR.PY` (Incluye navegador web como interfaz grafica). El uso promedio de RAM es de 1152 MB. El pico maximo detectado fue de 1469 MB. 

> Ejecucion realizada directamente sobre `ARMADOR.PY` (Interaccion mediante terminal de comandos). El uso promedio de RAM fue de 325 MB. El pico maximo fue de 636 MB.

## Consumo al producir 4 videos SEGUIDOS:
> Ejecucion realizada desde `COORDINADOR.PY` (Incluye navegador web como interfaz grafica). El uso promedio de RAM fue de: 1173 MB. El pico maximo fue de: 1473 MB. 

> Ejecucion realizada directamente sobre `ARMADOR.PY` (Interaccion mediante terminal de comandos). El uso promedio de RAM fue de: 303 MB. El pico maximo fue de: 640 MB.

## ¿Que incluye el consumo de `COORDINADOR.PY`?
> `COORDINADOR.PY` Incluye el arbol completo de procesos, o en palabras mas sencillas, `ARMADOR.PY` (Y sus respectivos modulos) + Servidor de Flask API + Instancia en Navegador Web + Motor Nativo de FFMPEG.

## ¿Que incluye el consumo de `ARMADOR.PY`?

> `ARMADOR.PY` Incluye el arbol de procesos pertenecientes al Backend, o en palabras mas sencillas, `ARMADOR.PY` (Y sus respectivos modulos) + Motor Nativo de FFMPEG.

## ¿Que demuestran estas ejecuciones?

> Estas ejecuciones permiten observar el consumo de memoria RAM que tiene el programa. En las mismas se observa que el consumo se mantiene estable al aumentar la cantidad de videos, demostrando que no tiene fugas de memoria y que puede producir tandas mayores sin aumentar el consumo de memoria RAM.