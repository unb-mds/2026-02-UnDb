"""RF30: semestre cursado na avaliação (#319)."""

import asyncio
import unittest
from datetime import datetime, timezone
from unittest import mock
from uuid import uuid4

from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import CheckConstraint, func, select
from sqlalchemy.exc import IntegrityError

from tests import test_avaliacao as base  # define o ambiente antes de importar app

from app.core import cache_publico
from app.domain import semestres
from app.main import app
from app.models.avaliacao import Avaliacao
from app.models.usuario import Usuario
from app.schemas import avaliacao as schemas_avaliacao
from app.models.professor import Professor
from app.models.turma import Turma
from app.schemas.avaliacao import AvaliacaoCreate
from app.services import avaliacao_service

DEZEMBRO_2026 = datetime(2026, 12, 5, 15, 0, tzinfo=timezone.utc)


class SemestreDominioTest(unittest.TestCase):
    def test_formato_aceita_apenas_ano_e_periodo_1_ou_2(self) -> None:
        for valor in ("2026.1", "2026.2", "1999.2"):
            with self.subTest(valor=valor):
                self.assertTrue(semestres.formato_valido(valor))
        for valor in ("2026.3", "2026.0", "26.1", "2026-1", "2026.12", " 2026.1", "２０２６.1"):
            with self.subTest(valor=valor):
                self.assertFalse(semestres.formato_valido(valor))

    def test_semestre_corrente_segue_o_calendario_de_brasilia(self) -> None:
        casos = (
            (datetime(2026, 1, 1, 3, 0, tzinfo=timezone.utc), "2026.1"),
            # 30/06 às 23h em Brasília ainda é o primeiro semestre.
            (datetime(2026, 7, 1, 2, 0, tzinfo=timezone.utc), "2026.1"),
            (datetime(2026, 7, 1, 3, 0, tzinfo=timezone.utc), "2026.2"),
            (datetime(2027, 1, 1, 2, 59, tzinfo=timezone.utc), "2026.2"),
        )
        for instante, esperado in casos:
            with self.subTest(instante=instante):
                self.assertEqual(semestres.semestre_corrente(instante), esperado)

    def test_posterior_ao_corrente(self) -> None:
        self.assertFalse(semestres.posterior_ao_corrente("2026.2", DEZEMBRO_2026))
        self.assertFalse(semestres.posterior_ao_corrente("2019.1", DEZEMBRO_2026))
        self.assertTrue(semestres.posterior_ao_corrente("2027.1", DEZEMBRO_2026))

    def test_ordena_por_ano_e_periodo(self) -> None:
        valores = {"2025.2", "2026.1", "2024.1"}
        self.assertEqual(semestres.ordenar(valores), ["2024.1", "2025.2", "2026.1"])
        self.assertEqual(
            semestres.ordenar(valores, decrescente=True), ["2026.1", "2025.2", "2024.1"]
        )


class SemestresElegiveisDominioTest(unittest.TestCase):
    def test_filtra_formato_e_futuro_e_ordena_do_mais_recente(self) -> None:
        turmas = {"2025.1", "2026.2", "2027.1", "2024.2", "2026.3", "2026/1"}

        self.assertEqual(semestres.elegiveis(turmas, DEZEMBRO_2026), ["2026.2", "2025.1", "2024.2"])

    def test_sem_turma_correspondente_nao_ha_opcao(self) -> None:
        self.assertEqual(semestres.elegiveis(set(), DEZEMBRO_2026), [])


class SemestreSchemaEModeloTest(unittest.TestCase):
    payload = {
        "professor_id": "00000000-0000-0000-0000-000000000001",
        "disciplina_id": "00000000-0000-0000-0000-000000000002",
        "didatica": 3,
        "dificuldade": "MEDIO",
        "chamada": True,
        "disponibiliza_material": False,
        "qualidade_material": None,
        "recomenda": True,
    }

    def test_semestre_e_opcional_e_ausencia_e_distinta_de_nulo(self) -> None:
        sem_campo = AvaliacaoCreate.model_validate(self.payload)
        nulo = AvaliacaoCreate.model_validate({**self.payload, "semestre": None})

        self.assertIsNone(sem_campo.semestre)
        self.assertNotIn("semestre", sem_campo.model_fields_set)
        self.assertIn("semestre", nulo.model_fields_set)

    def test_schema_rejeita_formato_invalido(self) -> None:
        for valor in ("2026.3", "2026-1", "26.1", "2026.1 ", "２０２６.1", 20261):
            with self.subTest(valor=valor), self.assertRaises(ValidationError):
                AvaliacaoCreate.model_validate({**self.payload, "semestre": valor})

    def test_coluna_nula_com_check_de_formato(self) -> None:
        coluna = Avaliacao.__table__.columns["semestre"]
        checks = {
            item.name
            for item in Avaliacao.__table__.constraints
            if isinstance(item, CheckConstraint)
        }

        self.assertTrue(coluna.nullable)
        self.assertEqual(coluna.type.length, 6)
        self.assertIn("ck_avaliacao_semestre", checks)


class SemestreRegistroTest(unittest.TestCase):
    setUp = base.RegistroAvaliacaoHttpTest.setUp
    tearDown = base.RegistroAvaliacaoHttpTest.tearDown

    def _enviar(self, **campos) -> tuple[int, dict]:
        with mock.patch.object(avaliacao_service, "_agora_utc", return_value=DEZEMBRO_2026):
            return asyncio.run(
                base.RegistroAvaliacaoHttpTest._request(
                    {**self.payload, **campos}, self.token_confirmado
                )
            )

    def _semestre_gravado(self) -> str | None:
        self.db.expire_all()
        return self.db.scalar(select(Avaliacao.semestre))

    def test_grava_semestre_sem_devolve_lo_na_resposta(self) -> None:
        status_code, resposta = self._enviar(semestre="2026.2")

        self.assertEqual(status_code, 200)
        self.assertEqual(self._semestre_gravado(), "2026.2")
        self.assertNotIn("semestre", resposta)

    def test_avaliacao_sem_semestre_continua_valida(self) -> None:
        status_code, _ = self._enviar()

        self.assertEqual(status_code, 200)
        self.assertIsNone(self._semestre_gravado())

    def test_rejeita_formato_invalido_e_semestre_futuro_sem_persistir(self) -> None:
        status_code, _ = self._enviar(semestre="2026.3")
        self.assertEqual(status_code, 422)

        status_code, resposta = self._enviar(semestre="2027.1")
        self.assertEqual(status_code, 422)
        self.assertEqual(resposta["detail"][0]["loc"], ["body", "semestre"])
        self.assertEqual(self.db.scalar(select(func.count()).select_from(Avaliacao)), 0)

    def test_substituicao_mantem_altera_ou_remove_o_semestre_sem_duplicar(self) -> None:
        self._enviar(semestre="2026.2")

        self._enviar(didatica=1)
        self.assertEqual(self._semestre_gravado(), "2026.2")

        self._enviar(semestre=None)
        self.assertIsNone(self._semestre_gravado())

        self._enviar(semestre="2026.2")
        self.assertEqual(self._semestre_gravado(), "2026.2")
        self.assertEqual(self.db.scalar(select(func.count()).select_from(Avaliacao)), 1)

    def test_rejeita_semestre_sem_turma_do_professor_na_disciplina(self) -> None:
        status_code, resposta = self._enviar(semestre="2025.1")

        self.assertEqual(status_code, 422)
        self.assertIn("turma", resposta["detail"][0]["msg"])
        self.assertEqual(self.db.scalar(select(func.count()).select_from(Avaliacao)), 0)

    def test_banco_rejeita_formato_invalido(self) -> None:
        self._enviar()
        avaliacao = self.db.scalar(select(Avaliacao))
        avaliacao.semestre = "2026.3"

        with self.assertRaises(IntegrityError):
            self.db.commit()
        self.db.rollback()


class SemestresElegiveisRotaTest(unittest.TestCase):
    def setUp(self) -> None:
        base.RegistroAvaliacaoHttpTest.setUp(self)
        cache_publico.limpar()
        outro_professor = Professor(nome="Outro Professor", departamento="CIC")
        self.db.add(outro_professor)
        self.db.flush()
        for semestre, professores, ativa in (
            ("2025.1", [self.professor], True),
            ("2024.2", [self.professor], False),
            ("2027.1", [self.professor], True),
            ("2023.1", [outro_professor], True),
        ):
            self.db.add(
                Turma(
                    disciplina=self.disciplina,
                    unidade=self.unidade,
                    codigo=f"T{semestre}",
                    semestre=semestre,
                    professores=professores,
                    ativa=ativa,
                )
            )
        self.db.commit()
        self.outro_professor_id = outro_professor.id

    def tearDown(self) -> None:
        cache_publico.limpar()
        base.RegistroAvaliacaoHttpTest.tearDown(self)

    def _get(self, professor_id, disciplina_id):
        with (
            mock.patch.object(avaliacao_service, "_agora_utc", return_value=DEZEMBRO_2026),
            TestClient(app) as cliente,
        ):
            return cliente.get(
                f"/api/professores/{professor_id}/disciplinas/{disciplina_id}/semestres"
            )

    def test_lista_semestres_das_turmas_ativas_do_professor_ate_o_corrente(self) -> None:
        resposta = self._get(self.professor.id, self.disciplina.id)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), {"semestres": ["2026.2", "2025.1"]})

    def test_par_sem_vinculo_retorna_404(self) -> None:
        outra = self._get(uuid4(), self.disciplina.id)

        self.assertEqual(outra.status_code, 404)

    def test_aceita_semestre_listado_e_rejeita_o_de_outro_professor(self) -> None:
        with mock.patch.object(avaliacao_service, "_agora_utc", return_value=DEZEMBRO_2026):
            aceito = asyncio.run(
                base.RegistroAvaliacaoHttpTest._request(
                    {**self.payload, "semestre": "2025.1"}, self.token_confirmado
                )
            )
            recusado = asyncio.run(
                base.RegistroAvaliacaoHttpTest._request(
                    {**self.payload, "semestre": "2023.1"}, self.token_confirmado
                )
            )

        self.assertEqual((aceito[0], recusado[0]), (200, 422))


class RecomendacaoPorSemestreDominioTest(unittest.TestCase):
    def test_percentual_inteiro_por_semestre_e_minimo_sem_valor(self) -> None:
        contagens = {
            "2025.2": semestres.ContagemSemestre(total=3, recomendacoes=2),
            "2025.1": semestres.ContagemSemestre(total=2, recomendacoes=2),
            "2026.1": semestres.ContagemSemestre(total=8, recomendacoes=1),
        }

        pontos = semestres.recomendacao_por_semestre(contagens, ["2026.2", "2025.1"], 3)

        self.assertEqual(
            pontos,
            [
                semestres.PontoSemestre("2025.1", False),
                semestres.PontoSemestre("2025.2", True, recomenda=67, total_avaliacoes=3),
                # 12,5% arredonda para 13, como no RF13.
                semestres.PontoSemestre("2026.1", True, recomenda=13, total_avaliacoes=8),
                semestres.PontoSemestre("2026.2", False),
            ],
        )

    def test_nao_agrupa_semestres_insuficientes_do_mesmo_ano(self) -> None:
        contagens = {
            "2025.1": semestres.ContagemSemestre(total=2, recomendacoes=2),
            "2025.2": semestres.ContagemSemestre(total=2, recomendacoes=0),
        }

        pontos = semestres.recomendacao_por_semestre(contagens, [], 3)

        self.assertEqual([p.dados_suficientes for p in pontos], [False, False])
        self.assertTrue(all(p.recomenda is None and p.total_avaliacoes is None for p in pontos))


class RecomendacaoPorSemestreRotaTest(unittest.TestCase):
    def setUp(self) -> None:
        base.RegistroAvaliacaoHttpTest.setUp(self)
        cache_publico.limpar()
        self.db.add(
            Turma(
                disciplina=self.disciplina,
                unidade=self.unidade,
                codigo="02",
                semestre="2025.1",
                professores=[self.professor],
            )
        )
        respostas = [("2026.2", True), ("2026.2", True), ("2026.2", False), ("2025.1", True)]
        respostas += [(None, False)] * 3
        for indice, (semestre, recomenda) in enumerate(respostas):
            usuario = Usuario(
                nome=f"Aluno {indice}",
                email=f"aluno{indice}@aluno.unb.br",
                password_hash="hash",
                email_confirmado=True,
            )
            self.db.add(usuario)
            self.db.flush()
            self.db.add(
                Avaliacao(
                    usuario_id=usuario.id,
                    professor_id=self.professor.id,
                    disciplina_id=self.disciplina.id,
                    didatica=3,
                    dificuldade="MEDIO",
                    chamada=True,
                    disponibiliza_material=False,
                    recomenda=recomenda,
                    semestre=semestre,
                )
            )
        self.db.commit()

    def tearDown(self) -> None:
        cache_publico.limpar()
        base.RegistroAvaliacaoHttpTest.tearDown(self)

    def _get(self, sufixo: str):
        with (
            mock.patch.object(avaliacao_service, "_agora_utc", return_value=DEZEMBRO_2026),
            TestClient(app) as cliente,
        ):
            return cliente.get(
                f"/api/professores/{self.professor.id}/disciplinas/{self.disciplina.id}{sufixo}"
            )

    def test_rota_publica_devolve_so_agregados_por_semestre(self) -> None:
        resposta = self._get("/recomendacao-por-semestre")

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(
            resposta.json(),
            {
                "professor_id": str(self.professor.id),
                "disciplina_id": str(self.disciplina.id),
                "minimo_avaliacoes": 3,
                "semestres": [
                    {"semestre": "2025.1", "dados_suficientes": False},
                    {
                        "semestre": "2026.2",
                        "dados_suficientes": True,
                        "recomenda": 67,
                        "total_avaliacoes": 3,
                    },
                ],
            },
        )

    def test_avaliacao_sem_semestre_segue_no_agregado_geral(self) -> None:
        geral = self._get("").json()

        self.assertEqual(geral["total_avaliacoes"], 7)
        self.assertNotIn("semestre", geral)

    def test_excluida_nao_entra_no_grafico(self) -> None:
        for avaliacao in self.db.scalars(select(Avaliacao).where(Avaliacao.semestre == "2026.2")):
            avaliacao.excluido_em = DEZEMBRO_2026
            break
        self.db.commit()

        pontos = self._get("/recomendacao-por-semestre").json()["semestres"]

        self.assertEqual(pontos[1], {"semestre": "2026.2", "dados_suficientes": False})

    def test_nenhuma_resposta_individual_expoe_o_semestre(self) -> None:
        for schema in (
            schemas_avaliacao.AvaliacaoResponse,
            schemas_avaliacao.MinhaAvaliacaoResponse,
            schemas_avaliacao.AvaliacaoAgregadaSuficienteResponse,
            schemas_avaliacao.AvaliacaoAgregadaInsuficienteResponse,
        ):
            with self.subTest(schema=schema.__name__):
                self.assertNotIn("semestre", schema.model_fields)
        # Em todo o contrato, o campo semestre só existe na entrada da avaliação e
        # nos agregados por semestre (AC30-08), além do dado público da turma.
        componentes = app.openapi()["components"]["schemas"]
        com_semestre = {
            nome
            for nome, schema in componentes.items()
            if "semestre" in schema.get("properties", {})
        }
        self.assertEqual(
            com_semestre,
            {
                "AvaliacaoCreate",
                "PontoSemestreInsuficienteResponse",
                "PontoSemestreSuficienteResponse",
                "TurmaInstitucionalResponse",
            },
        )


if __name__ == "__main__":
    unittest.main()
