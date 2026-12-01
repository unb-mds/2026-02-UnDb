"""Cache em memória, por processo, das respostas do catálogo institucional.

Disciplinas, professores e turmas só mudam na importação do SIGAA. Servir essas
leituras da memória evita acordar o compute do Neon a cada GET; a importação
roda em outro processo, então a validade é garantida apenas pelo TTL.

Não use para dados que dependem de avaliações, comentários ou moderação:
para esses, use `cache_publico`.
"""

from app.core import config
from app.core.cache_ttl import CacheTTL

_cache = CacheTTL(lambda: config.CATALOGO_CACHE_TTL)

obter_ou_carregar = _cache.obter_ou_carregar
limpar = _cache.limpar
