from dataclasses import dataclass
from datetime import date, datetime

PRIORITY_WEIGHTS: dict[str, int] = {
    "baja": 1,
    "media": 2,
    "alta": 3,
}


@dataclass
class Task:
    """Representa una tarea dentro del sistema de productividad."""

    id: int
    descripcion: str
    prioridad: str
    fecha_vencimiento: str

    def __post_init__(self) -> None:
        if isinstance(self.id, bool) or not isinstance(self.id, int) or self.id <= 0:
            raise ValueError("El ID debe ser un número entero positivo.")

        if not isinstance(self.descripcion, str) or not self.descripcion.strip():
            raise ValueError("La descripción no puede estar vacía.")
        self.descripcion = self.descripcion.strip()

        if not isinstance(self.prioridad, str):
            raise ValueError("La prioridad debe ser una cadena de texto.")
        normalized_priority = self.prioridad.strip().lower()
        if normalized_priority not in PRIORITY_WEIGHTS:
            raise ValueError("La prioridad debe ser 'baja', 'media' o 'alta'.")
        self.prioridad = normalized_priority

        self.fecha_vencimiento = self._normalize_due_date(self.fecha_vencimiento)

    @staticmethod
    def _normalize_due_date(value: str | date | datetime) -> str:
        """Valida y normaliza la fecha de vencimiento al formato YYYY-MM-DD."""
        if isinstance(value, datetime):
            return value.date().isoformat()
        if isinstance(value, date):
            return value.isoformat()
        if not isinstance(value, str) or not value.strip():
            raise ValueError("La fecha de vencimiento es obligatoria (formato YYYY-MM-DD).")

        cleaned = value.strip()
        try:
            parsed = date.fromisoformat(cleaned)
        except ValueError as exc:
            raise ValueError("La fecha de vencimiento debe tener formato YYYY-MM-DD.") from exc
        return parsed.isoformat()

    @property
    def priority_weight(self) -> int:
        """Retorna el peso numérico asociado a la prioridad de la tarea."""
        return PRIORITY_WEIGHTS[self.prioridad]

    def to_dict(self) -> dict[str, int | str]:
        """Serializa la tarea a un diccionario compatible con JSON."""
        return {
            "id": self.id,
            "descripcion": self.descripcion,
            "prioridad": self.prioridad,
            "fecha_vencimiento": self.fecha_vencimiento,
        }
