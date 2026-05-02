import cv2
import numpy as np
from Core.Color import Color

class Fuentes():
    def __init__(self, ruta_imagen, area, posicion_inicial, posicion_final, numero_imagenes=24, metodo_refinamiento='color'):
        self.ruta_imagen = ruta_imagen
        self.area = area
        self.posicion_inicial = posicion_inicial
        self.posicion_final = posicion_final
        self.numero_imagenes = numero_imagenes
        self.metodo_refinamiento = metodo_refinamiento # 'color', 'borde', o 'mascara'
        self.imagen = self.leer_imagen()

    def leer_imagen(self):
        imagen = cv2.imread(self.ruta_imagen)
        if imagen is None:
            print(f"La imagen en {self.ruta_imagen} no existe")
            return None
        return imagen

    def refinar_seccion(self, seccion):
       
        if self.metodo_refinamiento == 'color':
            # eliminar fondo blanco
            hsv = cv2.cvtColor(seccion, cv2.COLOR_BGR2HSV)
            bajos = np.array([0, 0, 200]) 
            altos = np.array([180, 50, 255])
            mascara = cv2.inRange(hsv, bajos, altos)
            mascara_inv = cv2.bitwise_not(mascara)
            return cv2.bitwise_and(seccion, seccion, mask=mascara_inv)

        elif self.metodo_refinamiento == 'borde':

            # refinamiento por Canny para ajustar al contorno
            gris = cv2.cvtColor(seccion, cv2.COLOR_BGR2GRAY)
            bordes = cv2.Canny(gris, 100, 200)
            contornos, _ = cv2.findContours(bordes, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contornos:
                c = max(contornos, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(c)
                return seccion[y:y+h, x:x+w]
            return seccion

        return seccion # por si es "ninguno" o no coinciden

    def seleccionar_area(self):

        # recorte básico por coordenadas
        seccion = self.imagen[self.area.yInicial:self.area.yInicial + self.area.alto, 
                              self.area.xInicial:self.area.xInicial + self.area.ancho]
        
        # aplicar el refinamiento
        seccion_refinada = self.refinar_seccion(seccion)
        
        return seccion_refinada

    def generar_fuentes(self):
        if self.imagen is None:
            return

        dx = (self.posicion_final.posX - self.posicion_inicial.posX) / (self.numero_imagenes - 1)
        dy = (self.posicion_final.posY - self.posicion_inicial.posY) / (self.numero_imagenes - 1)

        for i in range(self.numero_imagenes):
            imagen_modificada = self.imagen.copy()
            
            nueva_posicion_x = int(self.posicion_inicial.posX + dx * i)
            nueva_posicion_y = int(self.posicion_inicial.posY + dy * i)

            # obtencion de la seccion ya refinada
            seccion_desplazada = self.seleccionar_area()

            # logica de pegado
            alto_efectivo = min(seccion_desplazada.shape[0], imagen_modificada.shape[0] - nueva_posicion_y)
            ancho_efectivo = min(seccion_desplazada.shape[1], imagen_modificada.shape[1] - nueva_posicion_x)

            if alto_efectivo <= 0 or ancho_efectivo <= 0:
                continue

            seccion_para_insertar = seccion_desplazada[:alto_efectivo, :ancho_efectivo]


            imagen_modificada[nueva_posicion_y:nueva_posicion_y + alto_efectivo,
                              nueva_posicion_x:nueva_posicion_x + ancho_efectivo] = seccion_para_insertar

            cv2.imwrite(f'imagen_desplazada_{i + 1:02d}.jpg', imagen_modificada)