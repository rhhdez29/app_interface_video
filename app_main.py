# app_main.py
# Aplicación principal basada en la clase Cameo (Capítulo 2)
# ¡AHORA MODIFICADO para ciclar filtros con la tecla 'f'!

import cv2
import filters  # Importa nuestro módulo de filtros (filters.py)
from managers import WindowManager, CaptureManager  # Importa las clases de gestión (managers.py)

class Cameo(object):
    """
    Clase principal que encapsula la lógica de la aplicación.
    """
    
    def __init__(self):
        # Inicializa el gestor de la ventana GUI.
        # Le pasamos el título de la ventana y el método (self.onKeypress)
        # que debe llamar cuando se presione una tecla.
        self._windowManager = WindowManager('Cameo', self.onKeypress)
        
        # Inicializa el gestor de captura de video.
        # cv2.VideoCapture(0) abre la cámara web predeterminada.
        # cv2.CAP_DSHOW es un backend preferido en Windows.
        # Le pasamos el windowManager para que pueda mostrar los frames
        # y 'True' para que la vista previa sea un espejo (mirror).
        self._captureManager = CaptureManager(
            cv2.VideoCapture(0, cv2.CAP_DSHOW), self._windowManager, True)
        
        # --- CAMBIOS AQUÍ ---
        # Crear una lista de todos los filtros del Capítulo 3
        # Esta lista contiene las *instancias* de las clases de filtro.
        self._filters = [
            None, # Sin filtro (para mostrar la imagen original)
            filters.BGRPortraCurveFilter(), # Filtro 1: Curva tipo Portra
            filters.SharpenFilter(),        # Filtro 2: Enfoque (convolución)
            filters.FindEdgesFilter(),      # Filtro 3: Detección de bordes (convolución)
            filters.BlurFilter(),           # Filtro 4: Desenfoque (convolución)
            filters.EmbossFilter(),         # Filtro 5: Relieve (convolución)
            "strokeEdges" # Un caso especial, ya que es una función, no una clase
        ]
        
        # Índice para rastrear qué filtro está seleccionado actualmente.
        # Comienza en 0 (None, sin filtro).
        self._filter_index = 0 
        
        # Nombres amigables para mostrar en la consola.
        self._filter_names = [
            "Normal",
            "Portra (Curva)",
            "Sharpen (Enfoque)",
            "Find Edges (Bordes)",
            "Blur (Desenfoque)",
            "Emboss (Relieve)",
            "Stroke Edges (Contorno)"
        ]
        
        # Imprime el filtro inicial al arrancar.
        print(f"Filtro actual: {self._filter_names[self._filter_index]}")
        # --- FIN DE CAMBIOS ---

    def run(self):
        """Ejecuta el bucle principal de la aplicación."""
        
        # Crea la ventana de la GUI.
        self._windowManager.createWindow()
        
        # Bucle principal: se ejecuta mientras la ventana esté creada.
        while self._windowManager.isWindowCreated:
            
            # 1. Capturar el frame
            # Llama a enterFrame() que "agarra" el frame de la cámara.
            self._captureManager.enterFrame()
            
            # 2. Obtener el frame
            # Obtiene el frame que fue "agarrado".
            frame = self._captureManager.frame
            
            if frame is not None:
                
                # --- CAMBIOS AQUÍ ---
                # 3. Aplicar el filtro seleccionado actualmente
                
                # Obtiene el filtro (o 'None' o 'str') de la lista usando el índice.
                current_filter = self._filters[self._filter_index]
                
                if current_filter is None:
                    # No hacer nada, 'frame' se queda como está (video normal).
                    pass
                elif isinstance(current_filter, str) and current_filter == "strokeEdges":
                    # Caso especial: 'strokeEdges' es una función.
                    # Se llama directamente y modifica el frame "in-place" (en el lugar).
                    filters.strokeEdges(frame, frame) 
                elif hasattr(current_filter, 'apply'):
                    # Caso normal: el filtro es un objeto (clase) con método 'apply'.
                    # Se llama al método y modifica el frame "in-place".
                    current_filter.apply(frame, frame)
                # --- FIN DE CAMBIOS ---

            # 4. Mostrar el frame y procesar eventos
            # Llama a exitFrame() que:
            # - Muestra el 'frame' (ya sea original o filtrado) en la ventana.
            # - Escribe a video/imagen si está activado.
            # - Libera el frame.
            self._captureManager.exitFrame()
            
            # Procesa cualquier evento de GUI (como cerrar la ventana)
            # o de teclado (que llamará a onKeypress).
            self._windowManager.processEvents()

    def onKeypress(self, keycode):
        """
        Maneja una pulsación de tecla.
        Este método es llamado por el WindowManager.
        
        espacio  -> Tomar una captura de pantalla.
        tab      -> Iniciar/detener la grabación de un screencast.
        f        -> Cambiar al siguiente filtro.
        escape   -> Salir.
        """
        
        if keycode == 32:  # espacio
            # Guarda el frame actual como una imagen.
            self._captureManager.writeImage('./screenshot.png')
            print("¡Captura de pantalla guardada!")
            
        elif keycode == 9:  # tab
            # Inicia o detiene la grabación de video.
            if not self._captureManager.isWritingVideo:
                print("Iniciando grabación de video...")
                self._captureManager.startWritingVideo('./screencast.avi')
            else:
                print("...Grabación de video detenida.")
                self._captureManager.stopWritingVideo()
        
        elif keycode == ord('f'): # Tecla 'f' para filtro
            
            # Avanza el índice de filtro.
            # Usa el operador módulo (%) para volver al inicio (0)
            # después de llegar al final de la lista.
            self._filter_index = (self._filter_index + 1) % len(self._filters)
            
            # Muestra el nombre del nuevo filtro en la consola.
            print(f"Filtro actual: {self._filter_names[self._filter_index]}")
        # --- FIN DE CAMBIOS ---
            
        elif keycode == 27:  # escape
            # Destruye la ventana, lo que detendrá el bucle en run().
            self._windowManager.destroyWindow()

if __name__ == "__main__":
    # Punto de entrada: crea una instancia de Cameo y ejecuta la aplicación.
    Cameo().run()