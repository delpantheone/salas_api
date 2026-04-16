from pydantic import BaseModel


class ReservaBase(BaseModel):
    usuario_id: int
    sala_id: int
    data: str
    hora_inicio: str
    hora_fim: str


class ReservaCreate(ReservaBase):
    pass


class ReservaOut(ReservaBase):
    id: int
    status: str
