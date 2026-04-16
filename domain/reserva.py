from typing import Self
from datetime import datetime
from dataclasses import dataclass
        
@dataclass
class Reserva:
    id: int
    usuario_id: int
    sala_id: int
    data: str
    hora_inicio: str
    hora_fim: str
    status: str = "active"

    def cancelar(self) -> bool:
        if self.status == 'canceled':
            return False
        self.status = 'canceled'
        return True

    def finalizar(self, hora_atual: str) -> bool:
        formato = '%H:%M'
        h_fim = datetime.strptime(self.hora_fim, formato)
        h_atual = datetime.strptime(hora_atual, formato)
        if h_atual > h_fim:
            self.status = 'finished'
            return True
        return False

    def duracao_em_horas(self) -> float:
        formato = '%H:%M'
        h_inicio = datetime.strptime(self.hora_inicio, formato)
        h_fim = datetime.strptime(self.hora_fim, formato)
        return ((h_fim - h_inicio).seconds // 3600)

    def conflita_com(self, outra_reserva: Self) -> bool:
        formato = '%H:%M'

        if self.sala_id != outra_reserva.sala_id or self.data != outra_reserva.data:
            return False

        r_inicio = datetime.strptime(outra_reserva.hora_inicio, formato).time()
        r_fim = datetime.strptime(outra_reserva.hora_fim, formato).time()
        h_inicio = datetime.strptime(self.hora_inicio, formato).time()
        h_fim = datetime.strptime(self.hora_fim, formato).time()
        return h_inicio < r_fim and r_inicio < h_fim
