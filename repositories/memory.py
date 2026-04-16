from dataclasses import dataclass, field

from domain.reserva import Reserva
from domain.sala import Sala
from domain.usuario import Usuario


@dataclass
class MemoryDB:
    usuarios: dict[int, Usuario] = field(default_factory=dict)
    salas: dict[int, Sala] = field(default_factory=dict)
    reservas: dict[int, Reserva] = field(default_factory=dict)
    emails: set[str] = field(default_factory=set)
    next_usuario_id = 1
    next_sala_id = 1
    next_reserva_id = 1


db = MemoryDB()
