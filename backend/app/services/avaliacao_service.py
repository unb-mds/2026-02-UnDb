from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.domain.avaliacoes import (
    AvaliacaoParaAgregacao,
    Dificuldade,
    QualidadeMaterial,
    ResultadoAgregado,
    agregar_avaliacoes,
    agregar_contagens,
)
from app.domain import semestres
from app.models.avaliacao import Avaliacao
from app.models.usuario import Usuario
from app.repositories import (
    avaliacao_repository,
    comentario_repository,
    professor_repository,
    turma_repository,
)
from app.schemas.avaliacao import AvaliacaoCreate, MinhaAvaliacaoResponse, MinhasAvaliacoesResponse
from app.services import moderacao_automatica_service
from app.repositories import retencao_repository
from fastapi import HTTPException


MIN_AVALIACOES_EXIBICAO = 3


class RecursoNaoEncontradoError(Exception):
    pass


class SemestreInvalidoError(ValueError):
    pass


def _agora_utc() -> datetime:
    return datetime.now(timezone.utc)


def _persistir_avaliacao(
    db: Session,
    usuario: Usuario,
    dados: AvaliacaoCreate,
) -> Avaliacao:
    return avaliacao_repository.salvar_ou_substituir(
        db,
        usuario_id=usuario.id,
        professor_id=dados.professor_id,
        disciplina_id=dados.disciplina_id,
        didatica=dados.didatica,
        dificuldade=dados.dificuldade,
        chamada=dados.chamada,
        disponibiliza_material=dados.disponibiliza_material,
        qualidade_material=dados.qualidade_material,
        recomenda=dados.recomenda,
        atualizado_em=_agora_utc(),
        semestre=dados.semestre,
        atualizar_semestre="semestre" in dados.model_fields_set,
    )


def _criar_ou_substituir_comentario(
    db: Session, avaliacao_id: UUID, texto: str | None
) -> UUID | None:
    """Cria uma nova versao PENDENTE do comentario, se texto for valido.

    - texto None: mantem comentario existente (re-envio de criterios).
    - texto invalido (0/501+): nada acontece, avaliacao continua valida.
    - texto valido: remove PENDENTE anterior e cria novo apontando ao
      PUBLICADO atual (se houver), preservando o texto publicado.
    """
    if texto is None:
        return

    pendente = comentario_repository.obter_pendente_por_avaliacao(db, avaliacao_id)
    if pendente is not None:
        comentario_repository.apagar(db, pendente)

    publicado = comentario_repository.obter_atual_por_avaliacao(db, avaliacao_id)
    substitui_id = publicado.id if publicado is not None else None

    versao = comentario_repository.criar(
        db, avaliacao_id=avaliacao_id, texto=texto, substitui_id=substitui_id
    )
    return versao.id


def _validar_semestre(db: Session, dados: AvaliacaoCreate) -> None:
    semestre = dados.semestre
    if semestre is None:
        return
    if not semestres.formato_valido(semestre):
        raise SemestreInvalidoError("semestre deve seguir o formato AAAA.N, com N igual a 1 ou 2")
    if semestres.posterior_ao_corrente(semestre, _agora_utc()):
        raise SemestreInvalidoError("semestre nao pode ser posterior ao semestre corrente")
    elegiveis = _semestres_elegiveis(db, dados.professor_id, dados.disciplina_id)
    if semestre not in elegiveis:
        raise SemestreInvalidoError("nao ha turma do professor na disciplina nesse semestre")


def _semestres_elegiveis(db: Session, professor_id: UUID, disciplina_id: UUID) -> list[str]:
    return semestres.elegiveis(
        turma_repository.listar_semestres_professor_disciplina(db, professor_id, disciplina_id),
        _agora_utc(),
    )


def _resolver_par(db: Session, professor_id: UUID, disciplina_id: UUID) -> UUID:
    professor = avaliacao_repository.obter_professor(db, professor_id)
    if professor is None:
        raise RecursoNaoEncontradoError("professor nao encontrado")
    if avaliacao_repository.obter_disciplina(db, disciplina_id) is None:
        raise RecursoNaoEncontradoError("disciplina nao encontrada")
    if not turma_repository.existe_vinculo_professor_disciplina(db, professor.id, disciplina_id):
        raise RecursoNaoEncontradoError("professor nao possui vinculo com a disciplina")
    return professor.id


def listar_semestres_elegiveis(db: Session, professor_id: UUID, disciplina_id: UUID) -> list[str]:
    """Opções de semestre do formulário (RF30, AC30-02): dado público das turmas."""
    professor_id = _resolver_par(db, professor_id, disciplina_id)
    return _semestres_elegiveis(db, professor_id, disciplina_id)


@dataclass(frozen=True)
class RecomendacaoPorSemestre:
    professor_id: UUID
    disciplina_id: UUID
    minimo_avaliacoes: int
    semestres: list[semestres.PontoSemestre]


def consultar_recomendacao_por_semestre(
    db: Session, professor_id: UUID, disciplina_id: UUID
) -> RecomendacaoPorSemestre:
    """Evolução da recomendação do par professor e disciplina (RF30, AC30-05)."""
    professor_id = _resolver_par(db, professor_id, disciplina_id)
    return RecomendacaoPorSemestre(
        professor_id=professor_id,
        disciplina_id=disciplina_id,
        minimo_avaliacoes=MIN_AVALIACOES_EXIBICAO,
        semestres=semestres.recomendacao_por_semestre(
            avaliacao_repository.contar_recomendacoes_por_semestre(db, professor_id, disciplina_id),
            _semestres_elegiveis(db, professor_id, disciplina_id),
            MIN_AVALIACOES_EXIBICAO,
        ),
    )


def registrar_avaliacao(
    db: Session,
    usuario: Usuario,
    dados: AvaliacaoCreate,
) -> Avaliacao:
    conta = retencao_repository.bloquear_conta(db, usuario.id)
    if conta is None or conta.excluido_em is not None:
        raise HTTPException(401, "Sessao invalida.")
    professor = avaliacao_repository.obter_professor(db, dados.professor_id)
    if professor is None:
        raise RecursoNaoEncontradoError("professor nao encontrado")
    if professor.id != dados.professor_id:
        dados = dados.model_copy(update={"professor_id": professor.id})
    anterior = avaliacao_repository.obter_por_avaliador_professor_disciplina(
        db, usuario.id, dados.professor_id, dados.disciplina_id
    )
    if anterior is not None and anterior.excluido_em is not None:
        raise HTTPException(409, "Avaliacao em descarte. Tente novamente apos a purga.")
    if avaliacao_repository.obter_disciplina(db, dados.disciplina_id) is None:
        raise RecursoNaoEncontradoError("disciplina nao encontrada")
    if not turma_repository.existe_vinculo_professor_disciplina(
        db, dados.professor_id, dados.disciplina_id
    ):
        raise RecursoNaoEncontradoError("professor nao possui vinculo com a disciplina")
    _validar_semestre(db, dados)

    try:
        avaliacao = _persistir_avaliacao(db, usuario, dados)
        versao_id = _criar_ou_substituir_comentario(db, avaliacao.id, dados.comentario)
        db.commit()
    except Exception:
        db.rollback()
        raise

    estado = moderacao_automatica_service.processar(db, versao_id) if versao_id else None
    db.refresh(avaliacao)
    avaliacao._comentario_estado = estado
    return avaliacao


@dataclass(frozen=True)
class ProfessorInstitucional:
    id: UUID
    nome: str
    departamento: str
    departamento_nome: str | None = None


@dataclass(frozen=True)
class DisciplinaInstitucional:
    id: UUID
    codigo: str
    nome: str
    departamento: str
    departamento_nome: str | None = None


@dataclass(frozen=True)
class ConsultaAgregada:
    professor_id: UUID
    disciplina_id: UUID
    professor: ProfessorInstitucional
    disciplina: DisciplinaInstitucional
    total_avaliacoes: int
    dados_suficientes: bool
    criterios: ResultadoAgregado | None = None


@dataclass(frozen=True)
class ComparacaoProfessores:
    disciplina: DisciplinaInstitucional
    professores: list[ConsultaAgregada]


def consultar_agregado(
    db: Session,
    professor_id: UUID,
    disciplina_id: UUID,
) -> ConsultaAgregada:
    professor = avaliacao_repository.obter_professor(db, professor_id)
    if professor is None:
        raise RecursoNaoEncontradoError("professor nao encontrado")
    professor_id = professor.id
    disciplina = avaliacao_repository.obter_disciplina(db, disciplina_id)
    if disciplina is None:
        raise RecursoNaoEncontradoError("disciplina nao encontrada")
    if not turma_repository.existe_vinculo_professor_disciplina(db, professor_id, disciplina_id):
        raise RecursoNaoEncontradoError("professor nao possui vinculo com a disciplina")

    professor_institucional = ProfessorInstitucional(
        id=professor.id,
        nome=professor.nome,
        departamento=professor.departamento,
        departamento_nome=professor.departamento_nome,
    )
    disciplina_institucional = DisciplinaInstitucional(
        id=disciplina.id,
        codigo=disciplina.codigo,
        nome=disciplina.nome,
        departamento=disciplina.departamento,
        departamento_nome=disciplina.departamento_nome,
    )

    registros = avaliacao_repository.listar_por_professor_e_disciplina(
        db,
        professor_id,
        disciplina_id,
    )
    total = len(registros)
    if total < MIN_AVALIACOES_EXIBICAO:
        return ConsultaAgregada(
            professor_id=professor_id,
            disciplina_id=disciplina_id,
            professor=professor_institucional,
            disciplina=disciplina_institucional,
            total_avaliacoes=total,
            dados_suficientes=False,
        )

    criterios = agregar_avaliacoes(
        [
            AvaliacaoParaAgregacao(
                didatica=registro.didatica,
                dificuldade=Dificuldade(registro.dificuldade.value),
                chamada=registro.chamada,
                disponibiliza_material=registro.disponibiliza_material,
                qualidade_material=(
                    QualidadeMaterial(registro.qualidade_material.value)
                    if registro.qualidade_material is not None
                    else None
                ),
                recomenda=registro.recomenda,
            )
            for registro in registros
        ]
    )
    return ConsultaAgregada(
        professor_id=professor_id,
        disciplina_id=disciplina_id,
        professor=professor_institucional,
        disciplina=disciplina_institucional,
        total_avaliacoes=total,
        dados_suficientes=True,
        criterios=criterios,
    )


def _ordenar_comparacao(
    comparacao: list["ConsultaAgregada"],
    ordenar_por: Literal["recomendacao"],
) -> list["ConsultaAgregada"]:
    if ordenar_por != "recomendacao":
        raise ValueError("ordenar_por inválido")

    return sorted(
        comparacao,
        key=lambda resultado: (
            not resultado.dados_suficientes,
            -(resultado.criterios.recomenda if resultado.criterios else 0),
            -resultado.total_avaliacoes,
            resultado.professor.nome.casefold(),
        ),
    )


def comparar_professores(
    db: Session,
    disciplina_id: UUID,
    ordenar_por: Literal["recomendacao"] = "recomendacao",
) -> ComparacaoProfessores:
    disciplina = avaliacao_repository.obter_disciplina(db, disciplina_id)
    if disciplina is None:
        raise RecursoNaoEncontradoError("disciplina nao encontrada")

    disciplina_institucional = DisciplinaInstitucional(
        id=disciplina.id,
        codigo=disciplina.codigo,
        nome=disciplina.nome,
        departamento=disciplina.departamento,
        departamento_nome=disciplina.departamento_nome,
    )
    professores = professor_repository.listar_por_disciplina(db, disciplina_id)
    contagens_por_professor = avaliacao_repository.contar_por_disciplina_e_professores(
        db, disciplina_id, [professor.id for professor in professores]
    )
    comparacao = []
    for professor in professores:
        contagens = contagens_por_professor.get(professor.id)
        total = contagens.total if contagens is not None else 0
        criterios = None
        if contagens is not None and total >= MIN_AVALIACOES_EXIBICAO:
            criterios = agregar_contagens(contagens)

        comparacao.append(
            ConsultaAgregada(
                professor_id=professor.id,
                disciplina_id=disciplina_id,
                professor=ProfessorInstitucional(
                    id=professor.id,
                    nome=professor.nome,
                    departamento=professor.departamento,
                    departamento_nome=professor.departamento_nome,
                ),
                disciplina=disciplina_institucional,
                total_avaliacoes=total,
                dados_suficientes=criterios is not None,
                criterios=criterios,
            )
        )
    comparacao_ordenada = _ordenar_comparacao(comparacao, ordenar_por)
    return ComparacaoProfessores(
        disciplina=disciplina_institucional,
        professores=comparacao_ordenada,
    )


def listar_minhas_avaliacoes(
    db: Session, usuario: Usuario, pagina: int
) -> MinhasAvaliacoesResponse:
    registros, total = avaliacao_repository.listar_do_usuario(db, usuario.id, pagina)
    return MinhasAvaliacoesResponse(
        itens=[MinhaAvaliacaoResponse.model_validate(item) for item in registros],
        total=total,
        pagina=pagina,
        tamanho=10,
    )
