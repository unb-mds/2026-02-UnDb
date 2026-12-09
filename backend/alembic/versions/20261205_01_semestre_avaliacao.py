"""Semestre cursado, opcional, na avaliação (RF30, #319).

Migração aditiva: a coluna nasce nula e as avaliações existentes ficam sem semestre
(AC30-04). A constraint UNIQUE(usuario_id, professor_id, disciplina_id) não muda.
"""

from alembic import op
import sqlalchemy as sa

revision = "20261205_01"
down_revision = "20261117_05"
branch_labels = None
depends_on = None

# Mesma expressão de app.models.avaliacao.CHECK_SEMESTRE: AAAA.N com N = 1 ou 2.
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


def upgrade():
    with op.batch_alter_table("avaliacoes") as batch:
        batch.add_column(sa.Column("semestre", sa.String(6), nullable=True))
        batch.create_check_constraint("ck_avaliacao_semestre", CHECK_SEMESTRE)


def downgrade():
    with op.batch_alter_table("avaliacoes") as batch:
        batch.drop_constraint("ck_avaliacao_semestre", type_="check")
        batch.drop_column("semestre")
