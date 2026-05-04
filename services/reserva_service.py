from datetime import datetime
from typing import ValuesView

from domain.reserva import Reserva
from domain.sala import Sala
from domain.usuario import Usuario
from repositories.memory import db


class ErrosValidacoes(Exception):
    def __init__(self, mensagens: list[str]):
        self.mensagens = mensagens


def criar_usuario(nome: str, email: str) -> Usuario:
    erros: list[str] = []
    if email in db.emails:
        erros.append(f"O email '{email}' já existe no sistema")
    if nome in (u.nome for u in db.usuarios.values()):
        erros.append(f"O usuário '{nome}' já existe no sistema")
    if erros:
        raise ErrosValidacoes(erros)
    novo_usuario = Usuario(db.next_usuario_id, nome, email)
    db.next_usuario_id += 1
    db.usuarios[novo_usuario.id] = novo_usuario
    db.emails.add(novo_usuario.email)
    return novo_usuario


def listar_usuarios() -> ValuesView[Usuario]:
    return db.usuarios.values()


def criar_sala(nome: str, capacidade: int, bloco: str) -> Sala:
    erros: list[str] = []
    if capacidade <= 0:
        erros.append("Em uma sala deve caber no mínimo 1 pessoa")
    if nome in (s.nome for s in db.salas.values()):
        erros.append(f"A sala '{nome}' já existe no sistema")
    if erros:
        raise ErrosValidacoes(erros)
    sala = Sala(db.next_sala_id, nome, capacidade, bloco)
    db.next_sala_id += 1
    db.salas[sala.id] = sala
    return sala


def listar_salas() -> ValuesView[Sala]:
    return db.salas.values()


def criar_reserva(usuario_id: int, sala_id: int, data: str, hora_inicio: str, hora_fim: str) -> Reserva:
    erros: list[str] = []
    formato = "%H:%M"
    h_inicio = datetime.strptime(hora_inicio, formato)
    h_fim = datetime.strptime(hora_fim, formato)

    if not (db.usuarios.get(usuario_id)):
        erros.append(f"Usuário com id {usuario_id} não existe no sistema")
    if not (db.salas.get(sala_id)):
        erros.append(f"Sala com id {sala_id} não existe no sistema")
    if h_inicio.time() >= h_fim.time():
        erros.append("A hora final deve ser maior que a hora inicial")
    if h_inicio.time() < datetime.today().time():
        erros.append("A hora da reserva não pode ser inferior a hora atual")

    nova_reserva = Reserva(
        db.next_reserva_id, usuario_id, sala_id, data, hora_inicio, hora_fim
    )

    if nova_reserva.duracao_em_horas() > 2:
        erros.append("A duração da reserva deve ser de no máximo 2 horas")

    todas_reservas = db.reservas.values()

    if any(r.conflita_com(nova_reserva) for r in todas_reservas):
        erros.append("A sala já possui uma reserva neste horário")
    if atingiu_limite_diario(usuario_id, data, todas_reservas):
        erros.append("Usuário atingiu o limite de 2 reservas ativas para este dia")
    if erros:
        raise ErrosValidacoes(erros)

    db.next_reserva_id += 1
    db.reservas[nova_reserva.id] = nova_reserva
    return nova_reserva


def atingiu_limite_diario(usuario_id: int, data: str, reservas: ValuesView[Reserva], limite: int = 2) -> bool:
    ativas = [r for r in reservas if r.usuario_id == usuario_id and r.data == data and r.status == "active"]
    return len(ativas) >= limite


def listar_reservas() -> ValuesView[Reserva]:
    return db.reservas.values()


def listar_reservas_usuario(usuario_id: int) -> list[Reserva]:
    if not (reservas := [r for r in db.reservas.values() if r.usuario_id == usuario_id]):
        raise ErrosValidacoes([f"Não há reservas para o usuário com id: {usuario_id}"])
    return reservas


def buscar_reserva(reserva_id: int) -> Reserva:
    if not (reserva := db.reservas.get(reserva_id)):
        raise ErrosValidacoes(["Reserva não encontrada"])
    return reserva


def cancelar_reserva(reserva_id: int) -> Reserva:
    reserva = buscar_reserva(reserva_id)
    if not reserva.cancelar():
        raise ErrosValidacoes(["A reserva já está cancelada"])
    return reserva


def finalizar_reserva(reserva_id: int, hora_atual: str) -> Reserva:
    reserva = buscar_reserva(reserva_id)
    if not reserva.finalizar(hora_atual):
        raise ErrosValidacoes(["Não é possível finalizar uma reserva antes do fim"])
    return reserva
