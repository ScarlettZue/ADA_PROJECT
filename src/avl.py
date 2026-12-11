## Se importa la clase Task, que son las tareas que se guardan en el árbol.
from .models import Task


class AVLNode: ## Se define el nodo, cada nodo del árbol guarda una tarea
    def __init__(self, task: Task) -> None: ## Se inicializan los valores del nodo
        self.task = task
        self.left = None ## Hijo izquierdo
        self.right = None ## Hijo derecho
        self.height = 1 ## Empieza en 1 porque todavía no tiene hijos


class AVLTree: ## Se define el árbol como un objeto, aquí se ordenan las tareas por su ID
    def __init__(self) -> None: ## El árbol empieza vacío
        self.root = None

    def insert(self, task: Task) -> None: ## Función para agregar una tarea al árbol
        self.root = self._insert(self.root, task)

    def search(self, task_id: int) -> Task | None: ## Función para buscar una tarea por su ID
        node = self.root
        while node is not None:
            if task_id == node.task.id: ## Se encontró la tarea
                return node.task
            elif task_id < node.task.id: ## Si el ID es menor se va por la izquierda
                node = node.left
            else: ## Si es mayor se va por la derecha
                node = node.right
        return None ## Si llega hasta aquí es porque no existe

    def delete(self, task_id: int) -> bool: ## Función para eliminar una tarea por su ID
        if self.search(task_id) is None: ## Si no existe no hay nada que eliminar
            return False
        self.root = self._delete(self.root, task_id)
        return True

    def inorder(self) -> list[Task]: ## Función que devuelve las tareas ordenadas por ID
        tasks = []
        self._inorder(self.root, tasks)
        return tasks

    def get_height(self) -> int: ## Función que devuelve la altura del árbol
        return self._height(self.root)

    def is_balanced(self) -> bool: ## Función para verificar que el árbol está balanceado, se usa en las pruebas
        return self._is_balanced(self.root)

    def _insert(self, node, task): ## Se busca el lugar donde debe ir la tarea
        if node is None: ## Si el lugar está vacío, ahí se agrega
            return AVLNode(task)

        if task.id < node.task.id:
            node.left = self._insert(node.left, task)
        elif task.id > node.task.id:
            node.right = self._insert(node.right, task)
        else: ## Si no es menor ni mayor, es porque el ID ya existe
            raise ValueError(f"Ya existe una tarea con ID {task.id} en el árbol.")

        return self._rebalance(node) ## Se revisa si quedó balanceado

    def _delete(self, node, task_id): ## Se busca la tarea y se elimina
        if task_id < node.task.id:
            node.left = self._delete(node.left, task_id)
        elif task_id > node.task.id:
            node.right = self._delete(node.right, task_id)
        else:
            if node.right is None: ## Si no tiene hijo derecho, sube el izquierdo
                return node.left
            if node.left is None: ## Si no tiene hijo izquierdo, sube el derecho
                return node.right

            ## Si tiene los dos hijos, se reemplaza por la tarea que sigue
            siguiente = self._left_descendant(node.right)
            node.task = siguiente.task
            node.right = self._delete(node.right, siguiente.task.id) ## Se elimina la que quedó repetida

        return self._rebalance(node)

    def _left_descendant(self, node): ## Función para encontrar el ID menor, que es el que está más a la izquierda
        while node.left is not None:
            node = node.left
        return node

    def _height(self, node): ## Si el nodo está vacío la altura es 0
        if node is None:
            return 0
        return node.height

    def _update_height(self, node): ## Se toma la altura del hijo más alto y se le suma 1
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _balance_factor(self, node): ## Se restan las alturas para saber qué lado pesa más
        return self._height(node.left) - self._height(node.right)

    def _rebalance(self, node): ## Función para balancear el árbol, se usa al agregar o eliminar una tarea
        self._update_height(node)
        fe = self._balance_factor(node)

        if fe > 1: ## Pesa más el lado izquierdo
            if self._balance_factor(node.left) < 0: ## Si está en zigzag se hacen dos rotaciones
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        if fe < -1: ## Pesa más el lado derecho
            if self._balance_factor(node.right) > 0: ## Si está en zigzag se hacen dos rotaciones
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node ## Ya estaba balanceado

    def _rotate_right(self, x): ## Función para rotar a la derecha, sube y, y baja x
        y = x.left
        b = y.right

        y.right = x
        x.left = b

        ## Se actualizan las alturas
        self._update_height(x)
        self._update_height(y)
        return y

    def _rotate_left(self, x): ## Función para rotar a la izquierda, igual que la anterior pero al otro lado
        y = x.right
        b = y.left

        y.left = x
        x.right = b

        self._update_height(x)
        self._update_height(y)
        return y

    def _inorder(self, node, tasks): ## Primero el lado izquierdo, después el nodo y por último el derecho
        if node is None:
            return
        self._inorder(node.left, tasks)
        tasks.append(node.task)
        self._inorder(node.right, tasks)

    def _real_height(self, node): ## Se vuelve a calcular la altura desde cero
        if node is None:
            return 0
        return 1 + max(self._real_height(node.left), self._real_height(node.right))

    def _is_balanced(self, node): ## Se revisa nodo por nodo que la diferencia no sea mayor a 1
        if node is None:
            return True
        fe = self._real_height(node.left) - self._real_height(node.right)
        if abs(fe) > 1:
            return False
        return self._is_balanced(node.left) and self._is_balanced(node.right)
