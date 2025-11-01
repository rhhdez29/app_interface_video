# utils.py
# Contiene funciones de utilidad para los filtros del Capítulo 3
# (Este archivo no requiere cambios)

import cv2
import numpy
import scipy.interpolate # Usado para crear curvas a partir de puntos

def createCurveFunc(points):
    """
    Devuelve una *función* derivada de una lista de puntos de control.
    Ej: points = [(0, 0), (128, 192), (255, 255)]
    """
    if points is None:
        return None
    
    numPoints = len(points)
    if numPoints < 2:
        return None
    
    # Separa los puntos en listas 'x' e 'y'
    xs, ys = zip(*points)
    
    if numPoints < 4:
        # Interpolación lineal si hay pocos puntos
        kind = 'linear'
    else:
        # Interpolación cúbica (más suave) si hay suficientes puntos
        kind = 'cubic'
    
    # scipy.interpolate.interp1d crea y devuelve una función
    # que puede estimar valores 'y' para cualquier 'x' dado.
    return scipy.interpolate.interp1d(xs, ys, kind, bounds_error=False)

def createLookupArray(func, length=256):
    """
    Devuelve una Tabla de Búsqueda (LUT) para una función dada.
    Una LUT es un array que contiene los resultados pre-calculados
    de la función para cada posible valor de entrada (0 a 255).
    """
    if func is None:
        return None
    
    lookupArray = numpy.empty(length) # Crea un array vacío
    
    # Itera sobre todos los posibles valores de píxel (0-255)
    i = 0
    while i < length:
        # Llama a la función (ej. la función de curva) para 'i'
        func_i = func(i)
        
        # Guarda el resultado en la LUT.
        # Se asegura (clamping) de que el resultado esté entre 0 y 255.
        lookupArray[i] = min(max(0, func_i), length - 1)
        
        i += 1
    
    return lookupArray # Devuelve el array (la LUT)

def applyLookupArray(lookupArray, src, dst):
    """
    Mapea una fuente (src) a un destino (dst) usando una LUT.
    Esta operación es extremadamente rápida.
    """
    if lookupArray is None:
        return
    
    # Reemplaza cada valor de píxel en 'src'
    # por el valor correspondiente de la LUT.
    # Ej. Si src[0,0] es 10, dst[0,0] será lookupArray[10]
    dst[:] = lookupArray[src]

def createCompositeFunc(func0, func1):
    """Devuelve una composición de dos funciones (f(g(x)))."""
    if func0 is None:
        return func1
    if func1 is None:
        return func0
    
    # Devuelve una nueva función (lambda) que llama a func1
    # y luego llama a func0 con el resultado de func1.
    return lambda x: func0(func1(x))

def createFlatView(array):
    """
    Devuelve una vista 1D de un array de cualquier dimensionalidad.
    Es útil para aplicar la LUT eficientemente.
    """
    flatView = array.view()
    flatView.shape = array.size # Cambia la "forma" a 1D sin copiar datos
    return flatView