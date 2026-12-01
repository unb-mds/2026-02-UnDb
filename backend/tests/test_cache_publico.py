import unittest

from fastapi.testclient import TestClient

from app.core import cache_publico
from app.main import app

_ROTA_TESTE = "/__teste_cache_publico"


def _escrita_ok() -> dict:
    return {"ok": True}


app.add_api_route(_ROTA_TESTE, _escrita_ok, methods=["POST"])


class CachePublicoTest(unittest.TestCase):
    def setUp(self) -> None:
        cache_publico.limpar()
        self.chamadas = 0

    def tearDown(self) -> None:
        cache_publico.limpar()

    def carregar(self) -> int:
        self.chamadas += 1
        return self.chamadas

    def test_segunda_leitura_vem_do_cache(self) -> None:
        self.assertEqual(cache_publico.obter_ou_carregar("k", self.carregar, ttl=60), 1)
        self.assertEqual(cache_publico.obter_ou_carregar("k", self.carregar, ttl=60), 1)

    def test_escrita_bem_sucedida_limpa_o_cache(self) -> None:
        cache_publico.obter_ou_carregar("k", self.carregar, ttl=60)
        with TestClient(app) as cliente:
            cliente.post(_ROTA_TESTE)
        self.assertEqual(cache_publico.obter_ou_carregar("k", self.carregar, ttl=60), 2)

    def test_leitura_e_escrita_com_erro_nao_limpam(self) -> None:
        cache_publico.obter_ou_carregar("k", self.carregar, ttl=60)
        with TestClient(app) as cliente:
            cliente.get("/health")
            cliente.post("/rota-que-nao-existe")
        self.assertEqual(cache_publico.obter_ou_carregar("k", self.carregar, ttl=60), 1)


if __name__ == "__main__":
    unittest.main()
