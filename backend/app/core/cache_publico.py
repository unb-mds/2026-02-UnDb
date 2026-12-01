"""Cache curto, por processo, das leituras públicas que dependem de avaliações.

Cobre a avaliação agregada, a comparação de professores e os comentários
publicados. Robôs revisitam essas páginas a cada poucos minutos e, sem cache,
cada visita acorda o compute do Neon.

Qualquer escrita bem-sucedida na API (POST, PUT, PATCH, DELETE) limpa este
cache no middleware de `app.main`, então quem avalia, comenta ou modera vê o
resultado na hora. Escritas feitas fora deste processo (comandos, importação)
aparecem no máximo após `PUBLICO_CACHE_TTL` segundos.

As regras de exibição (mínimo de avaliações, sem nota geral) continuam no
serviço: o cache guarda a resposta já pronta, sem recalcular nada.
"""

from app.core import config
from app.core.cache_ttl import CacheTTL

_cache = CacheTTL(lambda: config.PUBLICO_CACHE_TTL)

obter_ou_carregar = _cache.obter_ou_carregar
limpar = _cache.limpar
