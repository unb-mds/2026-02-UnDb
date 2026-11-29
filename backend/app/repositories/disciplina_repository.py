from sqlalchemy import and_, case, func, or_, select, true
from sqlalchemy.orm import Session, selectinload

from app.domain.texto import normalizar_busca
from app.models.avaliacao import Avaliacao
from app.models.disciplina import Disciplina
from app.models.turma import Turma


def get_by_codigo(db: Session, codigo: str) -> Disciplina | None:
    return db.query(Disciplina).filter_by(codigo=codigo).first()


def create(
    db: Session,
    codigo: str,
    nome: str,
    departamento: str,
    identificador_externo: str | None = None,
) -> Disciplina:
    disciplina = Disciplina(
        codigo=codigo,
        identificador_externo=identificador_externo,
        nome=nome,
        nome_normalizado=normalizar_busca(nome),
        departamento=departamento,
    )
    db.add(disciplina)
    db.flush()
    return disciplina


def _filtro_codigo(codigo: str):
    return Disciplina.codigo.ilike(f"%{codigo.strip()}%")


def _filtro_nome(nome: str):
    termos = normalizar_busca(nome).split()
    if not termos:
        return None
    return and_(*(Disciplina.nome_normalizado.contains(termo) for termo in termos))


def listar(
    db: Session,
    codigo: str | None = None,
    nome: str | None = None,
    termo: str | None = None,
) -> list[Disciplina]:
    """Lista disciplinas; `codigo` e `nome` combinam por E.

    `termo` busca por código OU nome numa única consulta: primeiro as que casam
    pelo código, depois as demais que casam só pelo nome, ambas por código.
    """
    consulta = select(Disciplina)
    filtros = []
    if codigo is not None:
        filtros.append(_filtro_codigo(codigo))
    if nome is not None:
        filtro_nome = _filtro_nome(nome)
        if filtro_nome is not None:
            filtros.append(filtro_nome)
    if termo is not None:
        casa_codigo = _filtro_codigo(termo)
        filtro_nome = _filtro_nome(termo)
        filtros.append(or_(casa_codigo, filtro_nome if filtro_nome is not None else true()))
        consulta = consulta.order_by(case((casa_codigo, 0), else_=1))
    if filtros:
        consulta = consulta.where(and_(*filtros))
    consulta = consulta.order_by(Disciplina.codigo)
    return list(db.scalars(consulta).all())


def listar_turmas(db: Session, disciplina_id) -> list[Turma]:
    consulta = (
        select(Turma)
        .options(selectinload(Turma.professores))
        .where(Turma.disciplina_id == disciplina_id, Turma.ativa.is_(True))
        .order_by(Turma.semestre.desc(), Turma.codigo)
    )
    return list(db.scalars(consulta).unique().all())


def listar_mais_avaliadas(db: Session, limite: int = 6) -> list[tuple[Disciplina, int]]:
    contagens = (
        select(Avaliacao.disciplina_id, func.count(Avaliacao.id).label("total"))
        .where(Avaliacao.excluido_em.is_(None))
        .group_by(Avaliacao.disciplina_id)
        .subquery()
    )
    consulta = (
        select(Disciplina, contagens.c.total)
        .join(contagens, contagens.c.disciplina_id == Disciplina.id)
        .order_by(contagens.c.total.desc(), Disciplina.nome, Disciplina.id)
        .limit(limite)
    )
    return [(disciplina, total) for disciplina, total in db.execute(consulta).all()]
