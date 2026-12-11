"""Aplicación web Flask para la gestión de tareas con Max-Heap y Árbol AVL."""

from __future__ import annotations

import sys
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

# Permite ejecutar el servidor tanto con `python web/app.py` como con `python -m web.app`.
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.models import PRIORITY_WEIGHTS, Task
from src.task_manager import TaskManager


def _node_height(node: Any) -> int:
    """Retorna la altura de un nodo AVL o 0 si es None."""
    return int(node.height) if node is not None else 0


def _serialize_avl_node(node: Any) -> dict[str, Any] | None:
    """Serializa recursivamente el Árbol AVL para su visualización en la GUI."""
    if node is None:
        return None
    left_h = _node_height(node.left)
    right_h = _node_height(node.right)
    return {
        "task": node.task.to_dict(),
        "height": int(node.height),
        "balance_factor": left_h - right_h,
        "left": _serialize_avl_node(node.left),
        "right": _serialize_avl_node(node.right),
    }


def _trace_avl_search(root: Any, target_id: int) -> list[int]:
    """Obtiene la lista de IDs visitados al descender por el Árbol AVL."""
    visited: list[int] = []
    current = root
    while current is not None:
        visited.append(current.task.id)
        if target_id == current.task.id:
            break
        if target_id < current.task.id:
            current = current.left
        else:
            current = current.right
    return visited


def _sort_by_priority(tasks: list[Task]) -> list[Task]:
    """Ordena tareas por criterio de prioridad del Heap para visualización tabular."""
    return sorted(
        tasks,
        key=lambda t: (-PRIORITY_WEIGHTS.get(t.prioridad, 0), t.fecha_vencimiento, t.id),
    )


def _build_state(manager: TaskManager) -> dict[str, Any]:
    """Construye la respuesta JSON completa con el estado sincronizado de Heap y AVL."""
    heap_array = manager.get_priority_queue()
    indexed_tasks = manager.get_indexed_tasks()
    top_task = manager.heap.peek()

    return {
        "count": len(manager),
        "top_task": top_task.to_dict() if top_task is not None else None,
        "priority_queue": [task.to_dict() for task in heap_array],
        "priority_ordered": [task.to_dict() for task in _sort_by_priority(heap_array)],
        "indexed_tasks": [task.to_dict() for task in indexed_tasks],
        "avl_tree": _serialize_avl_node(manager.avl.root),
        "metrics": {
            "heap_size": len(manager.heap),
            "avl_size": len(indexed_tasks),
            "avl_height": manager.avl.get_height(),
            "avl_balanced": manager.avl.is_balanced(),
        },
    }


def _parse_task_id(raw_value: Any) -> int:
    """Convierte y valida un identificador entero positivo recibido desde el cliente."""
    if isinstance(raw_value, bool):
        raise ValueError("El ID debe ser un número entero positivo.")
    if isinstance(raw_value, int):
        task_id = raw_value
    elif isinstance(raw_value, str) and raw_value.strip():
        try:
            task_id = int(raw_value.strip())
        except ValueError as exc:
            raise ValueError("El ID debe ser un número entero válido.") from exc
    else:
        raise ValueError("El ID es obligatorio y debe ser un número entero positivo.")

    if task_id <= 0:
        raise ValueError("El ID debe ser un número entero positivo.")
    return task_id


def create_app(initial_manager: TaskManager | None = None) -> Flask:
    """Crea y configura la aplicación Flask conectada a `TaskManager`."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    # Contenedor mutable para permitir reiniciar el gestor en memoria sin estado global suelto.
    store: dict[str, TaskManager] = {
        "manager": initial_manager if initial_manager is not None else TaskManager()
    }

    def get_manager() -> TaskManager:
        return store["manager"]

    @app.get("/")
    def index() -> str:
        default_due = (date.today() + timedelta(days=3)).isoformat()
        return render_template("index.html", default_due=default_due)

    @app.get("/api/state")
    def api_state():
        return jsonify(_build_state(get_manager())), 200

    @app.post("/api/tasks")
    def api_add_task():
        payload = request.get_json(silent=True) or {}
        try:
            task_id = _parse_task_id(payload.get("id"))
            descripcion = payload.get("descripcion", "")
            prioridad = payload.get("prioridad", "")
            fecha_vencimiento = payload.get("fecha_vencimiento", "")

            task = get_manager().add_task(
                task_id=task_id,
                descripcion=descripcion,
                prioridad=prioridad,
                fecha_vencimiento=fecha_vencimiento,
            )
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        return (
            jsonify(
                {
                    "message": f"Tarea #{task.id} agregada al Heap y al Árbol AVL.",
                    "task": task.to_dict(),
                    "state": _build_state(get_manager()),
                }
            ),
            201,
        )

    @app.get("/api/tasks/<int:task_id>")
    def api_search_task(task_id: int):
        if task_id <= 0:
            return jsonify({"error": "El ID de búsqueda debe ser un entero positivo."}), 400

        manager = get_manager()
        start = time.perf_counter()
        task = manager.search_task(task_id)
        elapsed_ms = (time.perf_counter() - start) * 1000
        visited_ids = _trace_avl_search(manager.avl.root, task_id)

        if task is None:
            return (
                jsonify(
                    {
                        "found": False,
                        "task": None,
                        "visited_ids": visited_ids,
                        "search_time_ms": round(elapsed_ms, 4),
                        "message": f"No se encontró ninguna tarea con ID {task_id} en el Árbol AVL.",
                    }
                ),
                404,
            )

        return (
            jsonify(
                {
                    "found": True,
                    "task": task.to_dict(),
                    "visited_ids": visited_ids,
                    "search_time_ms": round(elapsed_ms, 4),
                    "message": f"Tarea #{task.id} localizada en el Árbol AVL.",
                }
            ),
            200,
        )

    @app.post("/api/tasks/complete-top")
    def api_complete_top():
        manager = get_manager()
        completed = manager.complete_top_task()
        if completed is None:
            return (
                jsonify(
                    {
                        "error": "La cola de prioridad está vacía. No hay tareas por completar.",
                        "state": _build_state(manager),
                    }
                ),
                404,
            )

        return (
            jsonify(
                {
                    "message": (
                        f"Tarea más prioritaria completada: #{completed.id} "
                        f"({completed.descripcion}). Eliminada de Heap y AVL."
                    ),
                    "task": completed.to_dict(),
                    "state": _build_state(manager),
                }
            ),
            200,
        )

    @app.delete("/api/tasks/<int:task_id>")
    def api_complete_by_id(task_id: int):
        manager = get_manager()
        removed = manager.complete_task_by_id(task_id)
        if not removed:
            return (
                jsonify(
                    {
                        "error": f"No existe una tarea con ID {task_id}.",
                        "state": _build_state(manager),
                    }
                ),
                404,
            )

        return (
            jsonify(
                {
                    "message": f"Tarea #{task_id} marcada como completada y eliminada de AVL y Heap.",
                    "state": _build_state(manager),
                }
            ),
            200,
        )

    @app.post("/api/tasks/load-example")
    def api_load_example():
        """Carga las 3 tareas del caso de ejemplo oficial del proyecto (IDs 101, 102, 103)."""
        fresh_manager = TaskManager()
        base_date = date.today()
        example_tasks = [
            (101, "Estudiar para el examen", "alta", (base_date + timedelta(days=2)).isoformat()),
            (102, "Comprar útiles escolares", "media", (base_date + timedelta(days=4)).isoformat()),
            (103, "Revisar correos electrónicos", "baja", (base_date + timedelta(days=6)).isoformat()),
        ]
        for tid, desc, prio, due in example_tasks:
            fresh_manager.add_task(tid, desc, prio, due)

        store["manager"] = fresh_manager
        return (
            jsonify(
                {
                    "message": "Ejemplo de la guía cargado (tareas 101, 102 y 103).",
                    "state": _build_state(fresh_manager),
                }
            ),
            200,
        )

    @app.post("/api/tasks/clear")
    def api_clear():
        """Limpia todas las tareas en memoria reiniciando el Heap y el Árbol AVL."""
        store["manager"] = TaskManager()
        return (
            jsonify(
                {
                    "message": "Se limpiaron todas las tareas del Montículo y del Árbol AVL.",
                    "state": _build_state(store["manager"]),
                }
            ),
            200,
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
