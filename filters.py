# filters.py
# Contiene las clases y funciones de filtro del Capítulo 3
# (Se actualizó una constante de cv2.cv.CV_8U a cv2.CV_8U)

import cv2
import numpy
import utils # Importa nuestro módulo de utilidades (utils.py)

def strokeEdges(src, dst, blurKsize=7, edgeKsize=5):
    """
    Filtro artístico "Contorno de Boceto".
    Es una función, no una clase. Modifica 'dst' in-place.
    """
    
    # 1. Aplicar un desenfoque de mediana para reducir ruido
    if blurKsize >= 3:
        blurredSrc = cv2.medianBlur(src, blurKsize)
        graySrc = cv2.cvtColor(blurredSrc, cv2.COLOR_BGR2GRAY)
    else:
        graySrc = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
    
    # 2. Detectar bordes usando el operador Laplaciano
    # CAMBIO: cv2.cv.CV_8U -> cv2.CV_8U (sintaxis moderna)
    cv2.Laplacian(graySrc, cv2.CV_8U, graySrc, ksize=edgeKsize)
    
    # 3. Invertir la imagen de bordes (negro -> blanco, blanco -> negro)
    # y normalizarla (rango 0-1). Esto será nuestro "canal alfa".
    normalizedInverseAlpha = (1.0 / 255) * (255 - graySrc)
    
    # 4. Separar los canales B, G, R de la imagen original
    channels = cv2.split(src)
    
    # 5. Multiplicar cada canal BGR por el "alfa" invertido.
    # Donde había un borde (alfa=0), el resultado es negro.
    # Donde no había borde (alfa=1), se mantiene el color original.
    for channel in channels:
        channel[:] = channel * normalizedInverseAlpha
        
    # 6. Unir los canales de nuevo en la imagen de destino 'dst'.
    cv2.merge(channels, dst)


class VFuncFilter(object):
    """
    Clase base para filtros que aplican una *función* a V (Valor/Brillo)
    o a todos los canales si es gris.
    Utiliza una Tabla de Búsqueda (LUT) para eficiencia.
    """
    def __init__(self, vFunc=None, dtype=numpy.uint8):
        # Longitud de la LUT (256 para 8 bits)
        length = numpy.iinfo(dtype).max + 1
        
        # Crea la Tabla de Búsqueda (LUT) a partir de la función
        # self._vLookupArray será un array de 256 elementos
        self._vLookupArray = utils.createLookupArray(vFunc, length)

    def apply(self, src, dst):
        """Aplica el filtro (la LUT) a la imagen."""
        # Crea vistas 1D de las imágenes
        srcFlatView = utils.createFlatView(src)
        dstFlatView = utils.createFlatView(dst)
        
        # Aplica la LUT
        utils.applyLookupArray(self._vLookupArray, srcFlatView, dstFlatView)

class VCurveFilter(VFuncFilter):
    """
    Un filtro que aplica una *curva* (definida por puntos) a V.
    Hereda de VFuncFilter.
    """
    def __init__(self, vPoints, dtype=numpy.uint8):
        # 1. Crea una *función* a partir de los puntos (ej. [(0,0), (255,255)])
        # 2. Llama al constructor de la clase padre (VFuncFilter)
        #    con esa función.
        VFuncFilter.__init__(self, utils.createCurveFunc(vPoints), dtype)

class BGRFuncFilter(object):
    """
    Clase base para filtros que aplican *diferentes funciones* a
    cada canal (B, G, R) por separado.
    """
    def __init__(self, vFunc=None, bFunc=None, gFunc=None, rFunc=None, dtype=numpy.uint8):
        length = numpy.iinfo(dtype).max + 1
        
        # Crea 3 LUTs, una para cada canal.
        # Permite "componer" una función de canal (ej. bFunc) con
        # una función general de valor (vFunc).
        self._bLookupArray = utils.createLookupArray(
            utils.createCompositeFunc(bFunc, vFunc), length)
        self._gLookupArray = utils.createLookupArray(
            utils.createCompositeFunc(gFunc, vFunc), length)
        self._rLookupArray = utils.createLookupArray(
            utils.createCompositeFunc(rFunc, vFunc), length)

    def apply(self, src, dst):
        """Aplica el filtro BGR."""
        # 1. Separa los canales
        b, g, r = cv2.split(src)
        
        # 2. Aplica la LUT correspondiente a cada canal
        utils.applyLookupArray(self._bLookupArray, b, b)
        utils.applyLookupArray(self._gLookupArray, g, g)
        utils.applyLookupArray(self._rLookupArray, r, r)
        
        # 3. Une los canales de nuevo
        cv2.merge([b, g, r], dst)

class BGRCurveFilter(BGRFuncFilter):
    """
    Un filtro que aplica *diferentes curvas* a cada canal BGR.
    Hereda de BGRFuncFilter.
    """
    def __init__(self, vPoints=None, bPoints=None, gPoints=None, rPoints=None, dtype=numpy.uint8):
        # Llama al constructor padre (BGRFuncFilter) pasando
        # *funciones* creadas a partir de los *puntos* de curva.
        BGRFuncFilter.__init__(self,
                               utils.createCurveFunc(vPoints),
                               utils.createCurveFunc(bPoints),
                               utils.createCurveFunc(gPoints),
                               utils.createCurveFunc(rPoints), dtype)

class BGRPortraCurveFilter(BGRCurveFilter):
    """
    Un filtro específico (tipo Kodak Portra) que hereda de BGRCurveFilter
    y define puntos de curva específicos en su constructor.
    """
    def __init__(self, dtype=numpy.uint8):
        BGRCurveFilter.__init__(
            self,
            # Puntos de curva (v, b, g, r) predefinidos
            vPoints=[(0, 0), (23, 20), (157, 173), (255, 255)],
            bPoints=[(0, 0), (41, 46), (231, 228), (255, 255)],
            gPoints=[(0, 0), (52, 47), (189, 196), (255, 255)],
            rPoints=[(0, 0), (69, 69), (213, 218), (255, 255)],
            dtype=dtype)

class VConvolutionFilter(object):
    """
    Clase base para filtros que aplican una *convolución* (kernel).
    """
    def __init__(self, kernel):
        self._kernel = kernel # Almacena la matriz (kernel) de convolución

    def apply(self, src, dst):
        """Aplica el filtro de convolución."""
        # cv2.filter2D aplica el kernel a la imagen src y guarda en dst
        # -1 indica que la profundidad de salida es la misma que la de entrada
        cv2.filter2D(src, -1, self._kernel, dst)

class SharpenFilter(VConvolutionFilter):
    """Filtro de Enfoque (Sharpen). Hereda de VConvolutionFilter."""
    def __init__(self):
        # Define un kernel de enfoque (realza el píxel central)
        kernel = numpy.array([[-1, -1, -1],
                               [-1,  9, -1],
                               [-1, -1, -1]])
        VConvolutionFilter.__init__(self, kernel)

class FindEdgesFilter(VConvolutionFilter):
    """Filtro de Búsqueda de Bordes. Hereda de VConvolutionFilter."""
    def __init__(self):
        # Define un kernel de detección de bordes (similar a un Laplaciano)
        kernel = numpy.array([[-1, -1, -1],
                               [-1,  8, -1],
                               [-1, -1, -1]])
        VConvolutionFilter.__init__(self, kernel)

class BlurFilter(VConvolutionFilter):
    """Filtro de Desenfoque (Blur). Hereda de VConvolutionFilter."""
    def __init__(self):
        # Define un kernel de desenfoque (promedio de 5x5)
        kernel = numpy.array([[0.04, 0.04, 0.04, 0.04, 0.04],
                               [0.04, 0.04, 0.04, 0.04, 0.04],
                               [0.04, 0.04, 0.04, 0.04, 0.04],
                               [0.04, 0.04, 0.04, 0.04, 0.04],
                               [0.04, 0.04, 0.04, 0.04, 0.04]])
        VConvolutionFilter.__init__(self, kernel)

class EmbossFilter(VConvolutionFilter):
    """Filtro de Relieve (Emboss). Hereda de VConvolutionFilter."""
    def __init__(self):
        # Define un kernel de relieve (detecta cambios en diagonal)
        kernel = numpy.array([[-2, -1, 0],
                               [-1,  1, 1],
                               [ 0,  1, 2]])
        VConvolutionFilter.__init__(self, kernel)