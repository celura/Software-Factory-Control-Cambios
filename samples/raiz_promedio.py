"""
=============================================================
 Proyecto : Raiz Promedio
 Archivo  : raiz_promedio.py
"""
import math

# este es un comentario
def raiz_promedio(valores):
    total = 0
    for valor in valores:
        total += math.sqrt(valor)
    return total / len(valores)


if __name__ == "__main__":
    datos = [1, 4, 9, 16]
    print(raiz_promedio(datos))
