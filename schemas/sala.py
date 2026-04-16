from pydantic import BaseModel


class SalaBase(BaseModel):
    nome: str
    capacidade: int
    bloco: str


class SalaCreate(SalaBase):
    pass


class SalaOut(SalaBase):
    id: int
