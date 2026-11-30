import logging
import os
import unittest

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "teste-local")

from app.core.safe_logging import FormatoSeguro
from app.domain.cliente_http import CATEGORIAS, classificar_cliente


class ClassificarClienteTest(unittest.TestCase):
    def test_robos_conhecidos(self) -> None:
        casos = {
            "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)": "googlebot",
            "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0)": "bingbot",
            "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2)": "gptbot",
            "Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)": "ahrefsbot",
            "Mozilla/5.0 (compatible; Bytespider; spider-feedback@bytedance.com)": "bytespider",
            "Mozilla/5.0 (compatible; QualquerCoisaBot/1.0)": "outro_robo",
        }
        for user_agent, esperado in casos.items():
            with self.subTest(user_agent=user_agent):
                self.assertEqual(classificar_cliente(user_agent), esperado)

    def test_navegador_servidor_e_ausente(self) -> None:
        navegador = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
        )
        self.assertEqual(classificar_cliente(navegador), "navegador")
        self.assertEqual(classificar_cliente("node"), "servidor")
        self.assertEqual(classificar_cliente("curl/8.5.0"), "servidor")
        self.assertEqual(classificar_cliente(None), "desconhecido")
        self.assertEqual(classificar_cliente("   "), "desconhecido")
        self.assertEqual(classificar_cliente("xyz"), "desconhecido")

    def test_resultado_sempre_e_categoria_fixa(self) -> None:
        for user_agent in ("<script>", "a" * 5000, "Mozilla/5.0 x", "Googlebot\nINJETADO"):
            self.assertIn(classificar_cliente(user_agent), CATEGORIAS)


class LogHttpClienteTest(unittest.TestCase):
    def _formatar(self, **extra) -> str:
        registro = logging.LogRecord("app.http", 20, __file__, 1, "http.resposta", (), None)
        for chave, valor in {
            "metodo": "GET",
            "rota": "/api/x",
            "status_http": 200,
            **extra,
        }.items():
            setattr(registro, chave, valor)
        return FormatoSeguro("%(message)s").format(registro)

    def test_registra_somente_categoria_valida(self) -> None:
        self.assertTrue(self._formatar(cliente="googlebot").endswith("cliente=googlebot"))
        self.assertNotIn("cliente=", self._formatar(cliente="Mozilla/5.0 (X11; Linux)"))
        self.assertNotIn("cliente=", self._formatar())


if __name__ == "__main__":
    unittest.main()
