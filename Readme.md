Proyecto: Filtros de Video en Tiempo Real con OpenCV

Este proyecto implementa una interfaz gráfica de usuario (GUI) en Python utilizando OpenCV para capturar video en tiempo real desde una cámara web. La aplicación permite al usuario aplicar una variedad de filtros de imagen en tiempo real, inspirados en los Capítulos 2 y 3 del libro "OpenCV: Computer Vision Projects with Python".

Características

Captura de Video en Vivo: Muestra la señal de la cámara web en una ventana.

Gestión Orientada a Objetos: El código está estructurado en clases (CaptureManager, WindowManager, Cameo) para una fácil extensibilidad.

Ciclo de Filtros: Permite al usuario cambiar entre diferentes filtros de imagen en tiempo real.

Funcionalidad de Grabación: Permite tomar capturas de pantalla (imágenes estáticas) y grabar "screencasts" (clips de video) de la salida filtrada.

Filtros Incluidos (Capítulo 3)

Puedes ciclar entre los siguientes filtros presionando la tecla 'f':

Normal: Video sin modificar.

Portra (Curva): Simula el balance de color de la película Kodak Portra.

Sharpen (Enfoque): Aplica un filtro de convolución para realzar los bordes.

Find Edges (Bordes): Filtro de convolución que resalta las orillas.

Blur (Desenfoque): Filtro de convolución que suaviza la imagen.

Emboss (Relieve): Filtro de convolución que da un efecto de relieve.

Stroke Edges (Contorno): Un filtro artístico que simula un boceto a lápiz.

Requisitos

Para ejecutar este proyecto, necesitarás las siguientes bibliotecas de Python:

python (versión 3.6 o superior)

opencv-python (para la captura de video y procesamiento de imagen)

numpy (para manipulación de arrays)

scipy (específicamente para la interpolación de curvas en los filtros)

Instalación

Clona o descarga este repositorio.

(Recomendado) Crea un entorno virtual:

python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate


Instala las dependencias:

pip install opencv-python numpy scipy


Ejecución

Para iniciar la aplicación, simplemente ejecuta el archivo app_main.py desde tu terminal:

python app_main.py


Controles

Mientras la aplicación está en ejecución, puedes usar las siguientes teclas:

f: Filtro - Cambia al siguiente filtro de la lista.

espacio: Captura de Pantalla - Guarda el frame actual como screenshot.png.

tab: Grabar Video - Inicia o detiene la grabación de un video llamado screencast.avi.

esc: Salir - Cierra la aplicación.