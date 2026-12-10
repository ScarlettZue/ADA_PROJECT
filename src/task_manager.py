from .avl import AVLTree
from .heap import BinaryHeap
from .models import Task


class TaskManager:
    """Coordina las operaciones del sistema manteniendo sincronizados Heap y AVL."""

    def __init__(
        self,
        heap: BinaryHeap | None = None,
        avl_tree: AVLTree | None = None,
    ) -> None:
        self.heap = heap if heap is not None else BinaryHeap()
        self.avl = avl_tree if avl_tree is not None else AVLTree()

    def __len__(self) -> int:
        return len(self.heap)

    def add_task(
        self,
        task_id: int,
        descripcion: str,
        prioridad: str,
        fecha_vencimiento: str,
    ) -> Task:
        """Crea una tarea, valida que el ID no exista y la inserta en AVL y Heap."""
        task = Task(
            id=task_id,
            descripcion=descripcion,
            prioridad=prioridad,
            fecha_vencimiento=fecha_vencimiento,
        )

        if self.avl.search(task.id) is not None:
            raise ValueError(f"Ya existe una tarea registrada con el ID {task.id}.")

        self.avl.insert(task)
        try:
            self.heap.insert(task)
        except Exception:
            # Evita desincronización si falla la inserción en el montículo.
            self.avl.delete(task.id)
            raise

        return task

    def search_task(self, task_id: int) -> Task | None:
        """Busca una tarea por su ID único usando el árbol AVL en O(log n)."""
        return self.avl.search(task_id)

    def complete_top_task(self) -> Task | None:
        """Extrae la tarea más prioritaria del Heap y la elimina también del AVL."""
        top_task = self.heap.extract_top()
        if top_task is None:
            return None

        self.avl.delete(top_task.id)
        return top_task

    def complete_task_by_id(self, task_id: int) -> bool:
        """Marca una tarea específica como completada eliminándola de AVL y Heap."""
        removed_from_avl = self.avl.delete(task_id)
        if not removed_from_avl:
            return False

        self.heap.remove_by_id(task_id)
        return True

    def get_priority_queue(self) -> list[Task]:
        """Retorna las tareas registradas en la cola de prioridad (Heap)."""
        return self.heap.to_list()

    def get_indexed_tasks(self) -> list[Task]:
        """Retorna las tareas ordenadas por ID mediante recorrido in-order del AVL."""
        return self.avl.inorder()
