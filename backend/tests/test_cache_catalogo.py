import os
import unittest
from uuid import uuid4

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "teste-local")

from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from app.core import cache_catalogo
from app.core.database import Base
from app.routers.disciplinas import listar_disciplinas, obter_disciplina
from app.routers.professores import listar_professores
from app.scrapers.sigaa_poc import Oferta
from app.services.sigaa_import_service import salvar_oferta


class CacheCatalogoTest(unittest.TestCase):
    def setUp(self) -> None:
        cache_catalogo.limpar()
        self.engine = create_engine("sqlite+pysqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine)
        salvar_oferta(
            self.db,
            Oferta(
                componente_codigo="CIC0002",
                componente_nome="FUNDAMENTOS TEÓRICOS DA COMPUTAÇÃO",
                turma_codigo="01",
                periodo="2026.2",
                docentes=("MARIA EMÍLIA",),
                componente_id="177942",
                unidade_id="637",
            ),
            "CIC",
            "DEPTO CIÊNCIAS DA COMPUTAÇÃO",
        )
        self.db.commit()
        self.consultas = 0

        @event.listens_for(self.engine, "before_cursor_execute")
        def contar(*_args) -> None:
            self.consultas += 1

    def tearDown(self) -> None:
        cache_catalogo.limpar()
        self.db.close()
        self.engine.dispose()

    def test_segunda_leitura_nao_consulta_o_banco(self) -> None:
        primeira = listar_disciplinas(self.db, termo="cic")
        apos_primeira = self.consultas
        segunda = listar_disciplinas(self.db, termo="cic")
        self.assertGreater(apos_primeira, 0)
        self.assertEqual(self.consultas, apos_primeira)
        self.assertEqual(primeira, segunda)
        self.assertEqual([d.codigo for d in segunda], ["CIC0002"])

        professores = listar_professores(self.db)
        antes = self.consultas
        self.assertEqual(listar_professores(self.db), professores)
        self.assertEqual(self.consultas, antes)

    def test_parametros_diferentes_tem_entradas_diferentes(self) -> None:
        self.assertEqual(len(listar_disciplinas(self.db, termo="cic")), 1)
        self.assertEqual(listar_disciplinas(self.db, termo="inexistente"), [])

    def test_404_nao_e_cacheado(self) -> None:
        for _ in range(2):
            with self.assertRaises(HTTPException):
                obter_disciplina(uuid4(), self.db)

    def test_ttl_zero_ou_negativo_desativa_o_cache(self) -> None:
        chamadas: list[int] = []

        def carregar() -> int:
            chamadas.append(1)
            return len(chamadas)

        self.assertEqual(cache_catalogo.obter_ou_carregar("k", carregar, ttl=0), 1)
        self.assertEqual(cache_catalogo.obter_ou_carregar("k", carregar, ttl=0), 2)
        self.assertEqual(cache_catalogo.obter_ou_carregar("x", carregar, ttl=-1), 3)


if __name__ == "__main__":
    unittest.main()
