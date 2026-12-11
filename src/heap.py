from .models import Task


class BinaryHeap:
    """Montículo binario máximo (Max-Heap) para gestionar tareas por prioridad.

    Desempata tareas con igual prioridad dando preferencia a la fecha de
    vencimiento más próxima y, en última instancia, al menor ID.
    """

    def __init__(self) -> None:
        self._data: list[Task] = []
        # Mapa auxiliar para localizar el índice de una tarea por ID en O(1) al eliminar.
        self._index_by_id: dict[int, int] = {}

    def __len__(self) -> int:
        return len(self._data)

    def is_empty(self) -> bool:
        """Indica si el montículo no contiene tareas."""
        return len(self._data) == 0

    def insert(self, task: Task) -> None:
        """Inserta una nueva tarea manteniendo la propiedad del montículo."""
        if task.id in self._index_by_id:
            raise ValueError(f"Ya existe una tarea con ID {task.id} en el montículo.")

        self._data.append(task)
        index = len(self._data) - 1
        self._index_by_id[task.id] = index
        self._heapify_up(index)

    def peek(self) -> Task | None:
        """Retorna la tarea más prioritaria sin extraerla, o None si está vacío."""
        if not self._data:
            return None
        return self._data[0]

    def extract_top(self) -> Task | None:
        """Extrae y retorna la tarea más prioritaria, o None si está vacío."""
        if not self._data:
            return None
        return self._remove_at(0)

    def remove_by_id(self, task_id: int) -> bool:
        """Elimina una tarea específica por su ID restaurando el montículo."""
        index = self._index_by_id.get(task_id)
        if index is None:
            return False
        self._remove_at(index)
        return True

    def to_list(self) -> list[Task]:
        """Retorna una copia del arreglo interno del montículo (raíz en índice 0)."""
        return list(self._data)

    def _remove_at(self, index: int) -> Task:
        """Elimina y retorna el elemento en `index` preservando el invariante del heap."""
        last_index = len(self._data) - 1
        removed = self._data[index]

        if index == last_index:
            self._data.pop()
            del self._index_by_id[removed.id]
            return removed

        last_task = self._data.pop()
        del self._index_by_id[removed.id]
        self._data[index] = last_task
        self._index_by_id[last_task.id] = index

        parent = (index - 1) // 2
        if index > 0 and self._has_higher_priority(self._data[index], self._data[parent]):
            self._heapify_up(index)
        else:
            self._heapify_down(index)

        return removed

    def _heapify_up(self, index: int) -> None:
        """Sube el elemento en `index` mientras tenga mayor prioridad que su padre."""
        while index > 0:
            parent = (index - 1) // 2
            if not self._has_higher_priority(self._data[index], self._data[parent]):
                break
            self._swap(index, parent)
            index = parent

    def _heapify_down(self, index: int) -> None:
        """Baja el elemento en `index` mientras algún hijo tenga mayor prioridad."""
        size = len(self._data)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            best = index

            if left < size and self._has_higher_priority(self._data[left], self._data[best]):
                best = left
            if right < size and self._has_higher_priority(self._data[right], self._data[best]):
                best = right

            if best == index:
                break

            self._swap(index, best)
            index = best

    def _swap(self, i: int, j: int) -> None:
        """Intercambia dos posiciones en el arreglo y actualiza el mapa de índices."""
        self._data[i], self._data[j] = self._data[j], self._data[i]
        self._index_by_id[self._data[i].id] = i
        self._index_by_id[self._data[j].id] = j

    @staticmethod
    def _has_higher_priority(first: Task, second: Task) -> bool:
        """Determina si `first` debe ubicarse por encima de `second` en el montículo."""
        if first.priority_weight != second.priority_weight:
            return first.priority_weight > second.priority_weight
        if first.fecha_vencimiento != second.fecha_vencimiento:
            return first.fecha_vencimiento < second.fecha_vencimiento
        return first.id < second.id
