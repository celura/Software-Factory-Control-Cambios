"""
=============================================================
 Proyecto : Utilidad de Restas
 Archivo  : restar.py
 Autor    : Equipo QA
 Fecha    : 2025-11-24
 Versión  : 0.1.0
 Descripción :
     Calculadora sencilla para restar números consecutivos de una lista.
 Entradas :
     - Lista de números (float o int).
 Salidas  :
     - Resultado de restar los números en orden.
=============================================================
"""

from typing import Iterable


def restar(valores: Iterable[float]) -> float:
    """Resta los valores en orden: a - b - c ..."""
    valores_iter = iter(valores)
    try:
        resultado = next(valores_iter)
    except StopIteration:
        raise ValueError("La lista de valores no puede estar vacía")

    for numero in valores_iter:
        resultado -= numero
    return resultado

# este es un comentario
# este es otro comentario
# este es otro comentario

if __name__ == "__main__":
    numeros = [100, 15, 7.5, 2]
    print(f"Resultado: {restar(numeros)}")
    print("Fin del programa")