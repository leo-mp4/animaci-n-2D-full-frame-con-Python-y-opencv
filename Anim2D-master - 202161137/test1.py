from Core.Fuentes import Fuentes
from Core.Area import Area           
from Core.Posicion2D import Posicion2D

# parametros de la animacion
mi_area = Area(xInicial=50, yInicial=50, ancho=200, alto=200)
pos_ini = Posicion2D(posX=0, posY=0)
pos_fin = Posicion2D(posX=500, posY=500)

# instanciar la clase Fuentes indicando el metodo de refinamiento

generador = Fuentes(
    ruta_imagen="prueba3.jpg", 
    area=mi_area, 
    posicion_inicial=pos_ini, 
    posicion_final=pos_fin, 
    numero_imagenes=24,
    metodo_refinamiento='color'  
)

# ejecutar la generación
generador.generar_fuentes()

print("Proceso completado. Revisa las imágenes generadas.")