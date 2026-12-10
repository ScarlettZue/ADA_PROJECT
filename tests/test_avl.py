## Se importan las librerias y lo que se va a probar.
import math
import random
import time

import pytest

from src.avl import AVLTree
from src.models import Task


def crear_tarea(id): ## Función para crear una tarea de prueba
    return Task(id, f"Tarea {id}", "media", "2026-12-20")


def crear_arbol(ids): ## Función para crear un árbol con varios IDs
    arbol = AVLTree()
    for id in ids:
        arbol.insert(crear_tarea(id))
    return arbol


def ids_en_orden(arbol): ## Devuelve solo los IDs del árbol
    return [tarea.id for tarea in arbol.inorder()]


## Pruebas de agregar, buscar y eliminar

def test_arbol_vacio():
    arbol = AVLTree()
    assert arbol.search(101) is None
    assert arbol.delete(101) is False
    assert arbol.inorder() == []
    assert arbol.get_height() == 0
    assert arbol.is_balanced()


def test_ejemplo_de_la_guia():
    arbol = AVLTree()
    arbol.insert(Task(101, "Estudiar para el examen", "alta", "2026-12-20"))
    arbol.insert(Task(102, "Comprar útiles escolares", "media", "2026-12-20"))
    arbol.insert(Task(103, "Revisar correos electrónicos", "baja", "2026-12-20"))

    assert arbol.search(102).descripcion == "Comprar útiles escolares"

    assert arbol.delete(101) is True
    assert arbol.search(101) is None
    assert ids_en_orden(arbol) == [102, 103]


def test_no_permite_id_repetido():
    arbol = crear_arbol([101, 102])
    with pytest.raises(ValueError):
        arbol.insert(crear_tarea(101))
    assert ids_en_orden(arbol) == [101, 102]


## Prueba de equilibrio

## Se prueban las 4 rotaciones, en todas el 20 debe quedar arriba
@pytest.mark.parametrize("ids", [
    [30, 20, 10], ## LL
    [10, 20, 30], ## RR
    [30, 10, 20], ## LR
    [10, 30, 20], ## RL
])
def test_rotaciones(ids):
    arbol = crear_arbol(ids)
    assert arbol.root.task.id == 20
    assert arbol.root.left.task.id == 10
    assert arbol.root.right.task.id == 30
    assert arbol.get_height() == 2


def test_secuencia_desbalanceada():
    ## Si no se balanceara, la altura sería 6
    arbol = crear_arbol([1, 2, 3, 4, 5, 6])
    assert arbol.root.task.id == 4
    assert arbol.get_height() == 3
    assert arbol.is_balanced()
    assert ids_en_orden(arbol) == [1, 2, 3, 4, 5, 6]


def test_is_balanced_detecta_desequilibrio():
    ## Se desbalancea el árbol a propósito
    arbol = crear_arbol([1, 2, 3])
    arbol.root.right.right = crear_arbol([4, 5]).root
    assert not arbol.is_balanced()


## Pruebas de eliminar

def test_eliminar_hoja():
    arbol = crear_arbol([20, 10, 30])
    assert arbol.delete(10) is True
    assert ids_en_orden(arbol) == [20, 30]


def test_eliminar_con_un_hijo():
    arbol = crear_arbol([20, 10, 30, 40])
    assert arbol.delete(30) is True
    assert arbol.root.right.task.id == 40


def test_eliminar_con_dos_hijos():
    arbol = crear_arbol([20, 10, 30, 25, 40])
    assert arbol.delete(20) is True
    assert arbol.root.task.id == 25 ## Es el que sigue después del 20
    assert ids_en_orden(arbol) == [10, 25, 30, 40]
    assert arbol.is_balanced()


def test_eliminar_obliga_a_rotar():
    ## Al eliminar el 30 el árbol queda desbalanceado
    arbol = crear_arbol([20, 10, 30, 5, 15])
    arbol.delete(30)
    assert arbol.root.task.id == 10
    assert ids_en_orden(arbol) == [5, 10, 15, 20]
    assert arbol.is_balanced()


def test_eliminar_obliga_a_rotar_al_otro_lado():
    arbol = crear_arbol([20, 10, 30, 25, 35])
    arbol.delete(10)
    assert arbol.root.task.id == 30
    assert ids_en_orden(arbol) == [20, 25, 30, 35]
    assert arbol.is_balanced()


def test_insertar_y_eliminar_al_azar():
    random.seed(7) ## Para que siempre salgan los mismos números
    ids = list(range(1, 301))
    random.shuffle(ids)
    arbol = AVLTree()

    for id in ids:
        arbol.insert(crear_tarea(id))
        assert arbol.is_balanced()

    random.shuffle(ids)
    while ids:
        assert arbol.delete(ids.pop()) is True
        assert arbol.is_balanced()
        assert ids_en_orden(arbol) == sorted(ids)


## Prueba de indexación

@pytest.mark.parametrize("n", [100, 1000, 10000])
def test_altura_logaritmica(n):
    ## Se agregan los IDs en orden, que es cuando más se desbalancea
    arbol = crear_arbol(range(1, n + 1))
    ## Altura máxima que puede tener un árbol AVL
    assert arbol.get_height() <= 1.44 * math.log2(n + 2)


def test_tiempo_de_busqueda():
    n = 10000
    arbol = crear_arbol(range(1, n + 1))
    lista = arbol.inorder()

    random.seed(7)
    buscados = [random.randint(1, n) for _ in range(500)]

    ## Se mide el tiempo del árbol
    inicio = time.perf_counter()
    for id in buscados:
        assert arbol.search(id).id == id
    tiempo_avl = time.perf_counter() - inicio

    ## Se hace la misma búsqueda con una lista para comparar los tiempos
    inicio = time.perf_counter()
    for id in buscados:
        for tarea in lista:
            if tarea.id == id:
                break
    tiempo_lista = time.perf_counter() - inicio

    print(f"\n{n} tareas, {len(buscados)} búsquedas, altura {arbol.get_height()}")
    print(f"AVL:   {tiempo_avl * 1000:.2f} ms")
    print(f"Lista: {tiempo_lista * 1000:.2f} ms")
    assert tiempo_avl < tiempo_lista
