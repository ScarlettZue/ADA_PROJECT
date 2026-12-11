# Sistema de Gestión de Tareas — Colas de Prioridad (Max-Heap) e Indexación con Árbol AVL

Aplicación web desarrollada en **Python (Flask)** para el curso de **Análisis y Diseño de Algoritmos I (ADA I)** que integra dos estructuras de datos implementadas desde cero y mantenidas en sincronización constante:

- **Montículo Binario (`BinaryHeap` / Max-Heap):** gestiona la cola de prioridad de tareas (`alta > media > baja`, desempatando por fecha de vencimiento más próxima y luego por menor ID), permitiendo consultar la tarea más urgente en $O(1)$ e insertar o extraer en $O(\log n)$.
- **Árbol AVL (`AVLTree`):** indexa las tareas por su identificador único (`id`) y realiza rotaciones automáticas (LL, RR, LR y RL) para garantizar búsqueda, inserción y eliminación en $O(\log n)$.
- **Coordinador (`TaskManager`):** sincroniza ambas estructuras para que toda alta o eliminación refleje el mismo conjunto de tareas en el Heap y en el Árbol AVL.

---

## Integrantes

- **Integrante 1 (Modelo, Max-Heap y TaskManager):** Valentina Nitola Alarcón
- **Integrante 2 (Árbol AVL y pruebas de indexación/equilibrio):** Lady Vanessa Matabanchoy
- **Integrante 3 (Aplicación Web Flask, GUI y Documentación):** *[Completar nombre completo]*

---

## Requisitos Previos

- **Python 3.10 o superior**
- **Git** (para clonar el repositorio)

---

## Estructura del Proyecto

```text
ADA_PROJECT/
├── src/
│   ├── __init__.py
│   ├── models.py          # Clase Task y validaciones de campos
│   ├── heap.py            # Implementación manual del Montículo Binario (Max-Heap)
│   ├── avl.py             # Implementación manual del Árbol AVL autobalanceado
│   └── task_manager.py    # Coordinador sincronizado entre Heap y AVL
├── web/
│   ├── app.py             # Servidor Flask y endpoints REST
│   ├── templates/
│   │   └── index.html     # Interfaz gráfica web (listas + visualizadores SVG)
│   └── static/
│       └── styles.css     # Estilos de la interfaz web
├── tests/
│   ├── test_heap.py       # Pruebas de inserción y eliminación del Heap
│   ├── test_avl.py        # Pruebas de indexación O(log n) y equilibrio AVL
│   └── test_manager.py    # Pruebas de sincronización entre estructuras
├── requirements.txt       # Dependencias (Flask, pytest)
└── README.md              # Guía de instalación, ejecución y pruebas
```

---

## Cómo Poner a Funcionar el Programa

### 1. Clonar el repositorio

```bash
git clone https://github.com/ScarlettZue/ADA_PROJECT.git
cd ADA_PROJECT
```

### 2. Crear y activar el entorno virtual (`.venv`)

**En Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**En Windows (CMD):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**En Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

```bash
pip install -r requirements.txt
```

### 4. Ejecutar la aplicación web

Desde la raíz del repositorio (`ADA_PROJECT`), ejecuta cualquiera de los dos comandos:

```bash
python web/app.py
```

o también:

```bash
python -m web.app
```

Luego abre tu navegador en:

👉 **http://127.0.0.1:5000**

---

## Uso de la Interfaz Web (GUI)

En la aplicación web podrás:

1. **Cargar el ejemplo oficial de la guía:** pulsa **"Cargar ejemplo (IDs 101–103)"** para insertar:
   - `ID 101`: *"Estudiar para el examen"* (Prioridad: `alta`)
   - `ID 102`: *"Comprar útiles escolares"* (Prioridad: `media`)
   - `ID 103`: *"Revisar correos electrónicos"* (Prioridad: `baja`)
2. **Agregar nuevas tareas:** completa ID único, descripción, prioridad y fecha de vencimiento. El sistema valida IDs duplicados y campos inválidos.
3. **Buscar por ID en el Árbol AVL:** consulta una tarea en $O(\log n)$, visualiza el tiempo de búsqueda en milisegundos y observa resaltada la ruta de nodos recorridos en el diagrama del Árbol AVL.
4. **Completar la tarea más prioritaria:** extrae la raíz del Max-Heap y la elimina automáticamente del Árbol AVL.
5. **Completar una tarea específica por ID:** desde cualquiera de las dos tablas, elimina la tarea de ambas estructuras manteniendo sus invariantes.
6. **Alternar entre vista de Lista y Árbol (SVG):** inspecciona en tiempo real tanto el arreglo/árbol del **Max-Heap** como el **Árbol AVL** con altura (`h`) y factor de equilibrio (`FE`) en cada nodo.

---

## Endpoints de la API Web

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `GET` | `/` | Renderiza la interfaz web principal. |
| `GET` | `/api/state` | Devuelve el estado sincronizado del Heap, el AVL y métricas. |
| `POST` | `/api/tasks` | Agrega una tarea en el Heap y en el Árbol AVL. |
| `GET` | `/api/tasks/<id>` | Busca una tarea por ID en el Árbol AVL y retorna traza y tiempo. |
| `POST` | `/api/tasks/complete-top` | Extrae la tarea más prioritaria del Heap y la elimina del AVL. |
| `DELETE` | `/api/tasks/<id>` | Completa y elimina una tarea específica en ambas estructuras. |
| `POST` | `/api/tasks/load-example` | Carga las 3 tareas de ejemplo de la guía (`101`, `102`, `103`). |
| `POST` | `/api/tasks/clear` | Reinicia ambas estructuras en memoria. |

---

## Cómo Ejecutar las Pruebas Automatizadas

Con el entorno virtual activado y desde la raíz del proyecto, ejecuta:

```bash
pytest -v
```

Para ver también los tiempos de comparación de búsqueda del Árbol AVL frente a búsqueda lineal:

```bash
pytest -v -s
```

---

## Complejidad Algorítmica

| Operación | Estructura | Complejidad |
| :--- | :--- | :--- |
| Insertar tarea | Max-Heap + Árbol AVL | $O(\log n)$ |
| Consultar tarea más prioritaria (`peek`) | Max-Heap | $O(1)$ |
| Completar tarea más prioritaria | Max-Heap + Árbol AVL | $O(\log n)$ |
| Buscar tarea por ID | Árbol AVL | $O(\log n)$ |
| Completar / Eliminar tarea por ID | Árbol AVL + Max-Heap | $O(\log n)$ |
| Listar tareas ordenadas por ID | Árbol AVL (`inorder`) | $O(n)$ |
