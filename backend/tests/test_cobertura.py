import os
import unittest
from decimal import Decimal
from uuid import uuid4

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "teste-local")

from datetime import datetime, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import cache_publico
from app.core.database import Base, get_db
from app.domain.cobertura import MIN_COBERTURA_N, ItemAvaliado, calcular_cobertura
from app.main import app
from app.models.avaliacao import Avaliacao
from app.models.disciplina import Disciplina
from app.models.enums import Dificuldade
from app.models.professor import Professor
from app.models.professor_correspondencia import ProfessorCorrespondencia
from app.models.unidade import Unidade
from app.models.usuario import Usuario
from app.services.cobertura_service import obter_painel


def _item(codigo: str, total: int, nome: str | None = None) -> ItemAvaliado:
    return ItemAvaliado(unidade_codigo=codigo, unidade_nome=nome, total_avaliacoes=total)


class RegraCoberturaTest(unittest.TestCase):
    def test_minimo_e_tres_pela_decisao_da_309(self):
        self.assertEqual(MIN_COBERTURA_N, 3)

    def test_conta_quem_atinge_o_minimo_por_unidade_e_no_total(self):
        painel = calcular_cobertura(
            professores=[_item("FGA", 3, "Faculdade do Gama"), _item("FGA", 2), _item("CIC", 7)],
            disciplinas=[_item("FGA", 0), _item("CIC", 3, "Ciência da Computação")],
        )
        self.assertEqual(painel.minimo_avaliacoes, 3)
        self.assertEqual((painel.professores.total, painel.professores.com_minimo), (3, 2))
        self.assertEqual(painel.professores.percentual, Decimal("66.7"))
        self.assertEqual(painel.disciplinas.percentual, Decimal("50.0"))
        fga = next(u for u in painel.unidades if u.codigo == "FGA")
        self.assertEqual(fga.nome, "Faculdade do Gama")
        self.assertEqual((fga.professores.com_minimo, fga.professores.total), (1, 2))
        self.assertEqual(fga.disciplinas.percentual, Decimal("0.0"))

    def test_ordem_alfabetica_ignora_acento_e_nunca_usa_cobertura(self):
        painel = calcular_cobertura(
            professores=[
                _item("Z", 9, "Zoologia"),
                _item("E", 0, "Estatística"),
                _item("C", 5, "Ciência Política"),
                _item("A", 0, "Ética Aplicada"),
            ],
            disciplinas=[],
        )
        self.assertEqual(
            [u.nome for u in painel.unidades],
            ["Ciência Política", "Estatística", "Ética Aplicada", "Zoologia"],
        )

    def test_unidade_sem_nome_usa_o_codigo_e_sem_itens_nao_tem_percentual(self):
        painel = calcular_cobertura(professores=[_item("XYZ", 1)], disciplinas=[])
        unidade = painel.unidades[0]
        self.assertEqual(unidade.nome, "XYZ")
        self.assertIsNone(unidade.disciplinas.percentual)
        self.assertEqual(unidade.disciplinas.total, 0)

    def test_base_vazia(self):
        painel = calcular_cobertura([], [])
        self.assertEqual(painel.unidades, [])
        self.assertIsNone(painel.professores.percentual)


class CoberturaIntegracaoTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite+pysqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.fabrica = sessionmaker(bind=self.engine)
        cache_publico.limpar()

    def tearDown(self):
        app.dependency_overrides.clear()
        cache_publico.limpar()
        self.engine.dispose()

    def _avaliar(self, db, professor, disciplina, quantidade, excluida=False):
        for _ in range(quantidade):
            usuario = Usuario(
                id=uuid4(), nome="Teste", email=f"{uuid4()}@aluno.unb.br", password_hash="x"
            )
            db.add(usuario)
            db.add(
                Avaliacao(
                    usuario_id=usuario.id,
                    professor_id=professor.id,
                    disciplina_id=disciplina.id,
                    didatica=4,
                    dificuldade=Dificuldade.MEDIO,
                    chamada=True,
                    disponibiliza_material=False,
                    recomenda=True,
                    excluido_em=datetime.now(timezone.utc) if excluida else None,
                )
            )

    def _popular(self, db: Session):
        db.add(Unidade(fonte="SIGAA", codigo="FGA", nome="Faculdade do Gama"))
        coberto = Professor(id=uuid4(), nome="Coberto", departamento="FGA")
        quase = Professor(id=uuid4(), nome="Quase", departamento="FGA")
        sem = Professor(id=uuid4(), nome="Sem", departamento="CIC")
        origem = Professor(id=uuid4(), nome="Duplicado", departamento="CIC")
        calculo = Disciplina(id=uuid4(), codigo="MAT1", nome="Cálculo", departamento="FGA")
        outra = Disciplina(id=uuid4(), codigo="CIC1", nome="APC", departamento="CIC")
        db.add_all([coberto, quase, sem, origem, calculo, outra])
        db.flush()
        db.add(ProfessorCorrespondencia(origem_id=origem.id, destino_id=sem.id, evidencia="teste"))
        self._avaliar(db, coberto, calculo, 3)
        self._avaliar(db, quase, calculo, 2)
        # Avaliação excluída não conta para a cobertura.
        self._avaliar(db, quase, calculo, 1, excluida=True)
        db.commit()

    def test_servico_conta_so_avaliacoes_ativas_e_ignora_reconciliados(self):
        with self.fabrica() as db:
            self._popular(db)
            painel = obter_painel(db)
        self.assertEqual((painel.professores.total, painel.professores.com_minimo), (3, 1))
        self.assertEqual(painel.professores.percentual, 33.3)
        self.assertEqual((painel.disciplinas.total, painel.disciplinas.com_minimo), (2, 1))
        self.assertEqual([u.codigo for u in painel.unidades], ["CIC", "FGA"])
        fga = painel.unidades[1]
        self.assertEqual(fga.nome, "Faculdade do Gama")
        self.assertEqual((fga.professores.com_minimo, fga.professores.total), (1, 2))

    def test_rota_publica_so_com_agregados(self):
        with self.fabrica() as db:
            self._popular(db)

        def sessao():
            with self.fabrica() as db:
                yield db

        app.dependency_overrides[get_db] = sessao
        with TestClient(app) as cliente:
            resposta = cliente.get("/api/cobertura")
        self.assertEqual(resposta.status_code, 200)
        self.assertNotEqual(resposta.headers.get("cache-control"), "no-store")
        corpo = resposta.json()
        self.assertEqual(corpo["minimo_avaliacoes"], 3)
        self.assertIn("atualizado_em", corpo)
        self.assertEqual(set(corpo["professores"]), {"total", "com_minimo", "percentual"})
        texto = resposta.text
        # AC32-01: nenhum critério, nome ou identificador de professor ou disciplina.
        for proibido in ("didatica", "recomenda", "dificuldade", "chamada", "Coberto", "MAT1"):
            self.assertNotIn(proibido, texto)

    def test_rota_usa_o_cache_publico(self):
        chamadas = []

        def sessao():
            chamadas.append(1)
            with self.fabrica() as db:
                yield db

        app.dependency_overrides[get_db] = sessao
        with TestClient(app) as cliente:
            primeira = cliente.get("/api/cobertura").json()
            with self.fabrica() as db:
                self._popular(db)
            segunda = cliente.get("/api/cobertura").json()
        self.assertEqual(primeira, segunda)


if __name__ == "__main__":
    unittest.main()
