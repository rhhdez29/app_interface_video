# managers.py
# Contiene las clases de gestión de GUI y captura del Capítulo 2
# (ACTUALIZADO para usar la sintaxis moderna de OpenCV 3/4)

import cv2
import numpy
import time

class CaptureManager(object):
    """
    Gestiona la captura de video desde una fuente (ej. cámara web).
    Se encarga de agarrar (grab) y recuperar (retrieve) frames,
    escribir a archivos de imagen o video, y mostrar la vista previa.
    """
    
    def __init__(self, capture, previewWindowManager=None, shouldMirrorPreview=False):
        
        self.previewWindowManager = previewWindowManager # El WindowManager (si existe)
        self.shouldMirrorPreview = shouldMirrorPreview   # Bool: ¿Voltear la vista previa?
        
        self._capture = capture      # El objeto cv2.VideoCapture
        self._channel = 0            # Canal de la cámara (no muy usado aquí)
        self._enteredFrame = False   # Flag: ¿Se ha "agarrado" (grab) un frame?
        self._frame = None           # Almacena el frame recuperado
        
        # Nombres de archivo (flags para escritura)
        self._imageFilename = None   # Si no es None, guarda una imagen
        self._videoFilename = None   # Si no es None, guarda video
        
        self._videoEncoding = None   # Codec para el video
        self._videoWriter = None     # El objeto cv2.VideoWriter
        
        # Variables para estimar FPS (Frames Por Segundo)
        self._startTime = None       # Hora de inicio de la captura
        self._framesElapsed = 0      # Contador de frames procesados
        self._fpsEstimate = None     # Estimación de FPS calculada

    @property
    def channel(self):
        """Propiedad para obtener el canal actual."""
        return self._channel
    
    @channel.setter
    def channel(self, value):
        """Propiedad para cambiar el canal de la cámara."""
        if self._channel != value:
            self._channel = value
            self._frame = None # Resetea el frame al cambiar de canal
            
    @property
    def frame(self):
        """
        Propiedad para obtener el frame actual.
        Si un frame fue "agarrado" (grab) pero no "recuperado" (retrieve),
        lo recupera aquí.
        """
        if self._enteredFrame and self._frame is None:
            # retrieve() devuelve (éxito, frame)
            success, frame = self._capture.retrieve()
            if success:
                self._frame = frame
            else:
                # Si falla, self._frame sigue siendo None
                pass 
        return self._frame
    
    @property
    def isWritingImage(self):
        """Flag (bool) que indica si se está esperando para escribir una imagen."""
        return self._imageFilename is not None

    @property
    def isWritingVideo(self):
        """Flag (bool) que indica si se está grabando video activamente."""
        return self._videoFilename is not None

    def enterFrame(self):
        """
        Captura el siguiente frame (operación 'grab').
        Esta operación debe ser rápida. La recuperación (retrieve)
        y el procesamiento se hacen después.
        """
        
        # Asegura que no llamemos a enterFrame() dos veces sin un exitFrame()
        assert not self._enteredFrame, 'previous enterFrame() had no matching exitFrame()'
        
        if self._capture is not None:
            # Intenta "agarrar" un frame de la cámara
            self._enteredFrame = self._capture.grab()

    def exitFrame(self):
        """
        Procesa el frame "agarrado".
        Lo muestra en la ventana, lo escribe en archivos (si está activado)
        y libera el frame.
        """
        
        # Si no se pudo recuperar un frame (ej. cámara desconectada), salir.
        if self.frame is None:
            self._enteredFrame = False
            return
            
        # Cálculo de FPS
        if self._framesElapsed == 0:
            # Primer frame: solo guarda la hora de inicio
            self._startTime = time.time()
        else:
            # Frames siguientes: calcula FPS estimado
            timeElapsed = time.time() - self._startTime
            self._fpsEstimate = self._framesElapsed / timeElapsed
        self._framesElapsed += 1
        
        # Mostrar en la ventana (si hay un WindowManager)
        if self.previewWindowManager is not None:
            if self.shouldMirrorPreview:
                # Voltea horizontalmente (efecto espejo)
                mirroredFrame = numpy.fliplr(self._frame).copy()
                self.previewWindowManager.show(mirroredFrame)
            else:
                self.previewWindowManager.show(self._frame)
                
        # Escribir a archivo de imagen (si se solicitó)
        if self.isWritingImage:
            cv2.imwrite(self._imageFilename, self._frame)
            self._imageFilename = None # Resetea el flag
            
        # Escribir al archivo de video (si se está grabando)
        self._writeVideoFrame()
        
        # Liberar el frame y resetear flags
        self._frame = None
        self._enteredFrame = False

    def writeImage(self, filename):
        """Solicita escribir el próximo frame a un archivo de imagen."""
        self._imageFilename = filename

    def startWritingVideo(self, filename, 
                          encoding=cv2.VideoWriter_fourcc('I', '4', '2', '0')): # Codec YUV (buena compatibilidad)
        """Inicia la grabación de video."""
        self._videoFilename = filename
        self._videoEncoding = encoding

    def stopWritingVideo(self):
        """Detiene la grabación de video."""
        self._videoFilename = None
        self._videoEncoding = None
        self._videoWriter = None # Libera el objeto VideoWriter

    def _writeVideoFrame(self):
        """Lógica interna para escribir un frame al archivo de video."""
        
        if not self.isWritingVideo:
            return
            
        if self._videoWriter is None:
            # --- Primer frame de la grabación ---
            # Necesitamos inicializar el cv2.VideoWriter
            
            # Obtener FPS de la cámara
            fps = self._capture.get(cv2.CAP_PROP_FPS)
            
            if fps == 0.0:
                # Si la cámara no reporta FPS, usamos nuestra estimación
                if self._framesElapsed < 20:
                    # No es fiable si tenemos pocos frames, no hacer nada
                    return
                else:
                    fps = self._fpsEstimate
            
            # Obtener tamaño (ancho y alto) del frame
            size = (int(self._capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    int(self._capture.get(cv2.CAP_PROP_FRAME_HEIGHT)))
                    
            # Crear el objeto VideoWriter
            self._videoWriter = cv2.VideoWriter(self._videoFilename, 
                                                self._videoEncoding, 
                                                fps, size)
        
        # Escribir el frame actual en el video
        self._videoWriter.write(self._frame)

class WindowManager(object):
    """
    Clase contenedora (wrapper) simple para la gestión de ventanas de OpenCV.
    """
    def __init__(self, windowName, keypressCallback=None):
        self.keypressCallback = keypressCallback # Función a llamar al presionar tecla
        self._windowName = windowName
        self._isWindowCreated = False

    @property
    def isWindowCreated(self):
        """Flag (bool) que indica si la ventana existe."""
        return self._isWindowCreated
        
    def createWindow(self):
        """Crea la ventana de la GUI."""
        cv2.namedWindow(self._windowName)
        self._isWindowCreated = True
        
    def show(self, frame):
        """Muestra un frame en la ventana."""
        cv2.imshow(self._windowName, frame)
        
    def destroyWindow(self):
        """Destruye la ventana de la GUI."""
        cv2.destroyWindow(self._windowName)
        self._isWindowCreated = False
        
    def processEvents(self):
        """
        Procesa los eventos de la GUI. Debe llamarse en cada ciclo del bucle.
        """
        # cv2.waitKey(1) espera 1ms por una tecla.
        # Devuelve -1 si no se presionó nada, o el código de la tecla.
        keycode = cv2.waitKey(1)
        
        if self.keypressCallback is not None and keycode != -1:
            # Si se presionó una tecla y hay un callback, llamarlo.
            # 0xFF es una máscara para asegurar compatibilidad entre sistemas.
            keycode &= 0xFF
            self.keypressCallback(keycode)