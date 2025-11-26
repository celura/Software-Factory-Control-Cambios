"""
=============================================================
 Proyecto : Utilidad de Sumas
 Archivo  : sumar.py
 Autor    : Equipo QA
 Fecha    : 2025-11-24
 Versión  : 0.1.0
 Descripción :
     Calculadora básica para sumar listas de números.
 Entradas :
     - Lista de números enteros.
 Salidas  :
     - Entero con el resultado de la suma.
=============================================================
"""

from typing import Iterable

def sumar(valores: Iterable[int]) -> int:
    total = 0
    for numero in valores:
        total += numero
    return total

if __name__ == "__main__":
    print(sumar([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))

# este es un comentario
# este es otro comentario
# este es otro comentario