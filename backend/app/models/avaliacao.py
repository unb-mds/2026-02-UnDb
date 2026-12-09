from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    SmallInteger,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import Dificuldade, QualidadeMaterial


# Formato AAAA.N (N = 1 ou 2) sem regex, para valer igual no PostgreSQL e no SQLite
# da suíte. A migração 20261205_01 cria a mesma expressão.
CHECK_SEMESTRE = (
    "semestre IS NULL OR ("
    "length(semestre) = 6"
    " AND substr(semestre, 1, 1) BETWEEN '0' AND '9'"
    " AND substr(semestre, 2, 1) BETWEEN '0' AND '9'"
    " AND substr(semestre, 3, 1) BETWEEN '0' AND '9'"
    " AND substr(semestre, 4, 1) BETWEEN '0' AND '9'"
    " AND substr(semestre, 5, 1) = '.'"
    " AND substr(semestre, 6, 1) IN ('1', '2'))"
)


class Avaliacao(Base):
    __tablename__ = "avaliacoes"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    usuario_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("usuarios.id"), nullable=False
    )
    professor_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("professores.id"), nullable=False
    )
    disciplina_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("disciplinas.id"), nullable=False
    )
    didatica: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dificuldade: Mapped[Dificuldade] = mapped_column(
        Enum(Dificuldade, name="dificuldade"), nullable=False
    )
    chamada: Mapped[bool] = mapped_column(Boolean, nullable=False)
    disponibiliza_material: Mapped[bool] = mapped_column(Boolean, nullable=False)
    qualidade_material: Mapped[QualidadeMaterial | None] = mapped_column(
        Enum(QualidadeMaterial, name="qualidade_material"), nullable=True
    )
    recomenda: Mapped[bool] = mapped_column(Boolean, nullable=False)
    # RF30: semestre cursado, opcional. Só aparece em agregados (AC30-08).
    semestre: Mapped[str | None] = mapped_column(String(6), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    excluido_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    purgar_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)

    usuario = relationship("Usuario", back_populates="avaliacoes")
    professor = relationship("Professor", back_populates="avaliacoes")
    disciplina = relationship("Disciplina", back_populates="avaliacoes")
    comentarios = relationship("ComentarioVersao", back_populates="avaliacao")

    __table_args__ = (
        CheckConstraint("didatica BETWEEN 1 AND 5", name="ck_avaliacao_didatica"),
        CheckConstraint(
            "(disponibiliza_material AND qualidade_material IS NOT NULL) OR "
            "(NOT disponibiliza_material AND qualidade_material IS NULL)",
            name="ck_avaliacao_qualidade_material",
        ),
        CheckConstraint(CHECK_SEMESTRE, name="ck_avaliacao_semestre"),
        UniqueConstraint(
            "usuario_id",
            "professor_id",
            "disciplina_id",
            name="uq_avaliacao_usuario_professor_disciplina",
        ),
    )
