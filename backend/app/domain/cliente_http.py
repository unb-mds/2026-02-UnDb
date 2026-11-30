"""Classifica o cliente HTTP em categorias fixas, sem guardar o user agent.

Serve para descobrir quais robôs mantêm o banco acordado (issue #300) sem
registrar dados que identifiquem o visitante: o log recebe só a categoria.
"""

import re

_ROBOS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (nome, re.compile(padrao, re.IGNORECASE))
    for nome, padrao in (
        ("googlebot", r"googlebot|google-inspectiontool|googleother|storebot-google"),
        ("bingbot", r"bingbot|bingpreview|msnbot"),
        ("applebot", r"applebot"),
        ("duckduckbot", r"duckduckbot|duckassistbot"),
        ("yandexbot", r"yandex"),
        ("baiduspider", r"baiduspider"),
        ("gptbot", r"gptbot|chatgpt-user|oai-searchbot"),
        ("claudebot", r"claudebot|claude-user|claude-searchbot|anthropic-ai"),
        ("perplexitybot", r"perplexitybot|perplexity-user"),
        ("bytespider", r"bytespider"),
        ("ccbot", r"ccbot"),
        ("amazonbot", r"amazonbot"),
        ("meta", r"facebookexternalhit|meta-externalagent|facebookbot"),
        ("ahrefsbot", r"ahrefs"),
        ("semrushbot", r"semrush"),
        ("mj12bot", r"mj12bot"),
        ("dotbot", r"dotbot"),
        ("petalbot", r"petalbot"),
        ("monitor", r"uptimerobot|betteruptime|pingdom|statuscake|render/|vercel-"),
    )
)
_ROBO_GENERICO = re.compile(r"bot|crawl|spider|slurp|scrap|fetch", re.IGNORECASE)
_SERVIDOR = re.compile(
    r"^(node|undici|python-requests|python-httpx|curl|wget|go-http-client|axios)", re.IGNORECASE
)
_NAVEGADOR = re.compile(r"mozilla/5\.0", re.IGNORECASE)

CATEGORIAS = frozenset(
    {nome for nome, _ in _ROBOS} | {"outro_robo", "servidor", "navegador", "desconhecido"}
)


def classificar_cliente(user_agent: str | None) -> str:
    if not user_agent or not user_agent.strip():
        return "desconhecido"
    texto = user_agent[:512]
    for nome, padrao in _ROBOS:
        if padrao.search(texto):
            return nome
    if _ROBO_GENERICO.search(texto):
        return "outro_robo"
    if _SERVIDOR.match(texto.strip()):
        return "servidor"
    if _NAVEGADOR.search(texto):
        return "navegador"
    return "desconhecido"
