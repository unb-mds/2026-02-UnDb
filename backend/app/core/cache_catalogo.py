"""Cache em memória, por processo, das respostas do catálogo institucional.

Disciplinas, professores e turmas só mudam na importação do SIGAA. Servir essas
leituras da memória evita acordar o compute do Neon a cada GET; a importação
roda em outro processo, então a validade é garantida apenas pelo TTL.

Não use para dados que dependem de avaliações, comentários ou moderação.
"""

import time
from collections import OrderedDict
from collections.abc import Callable, Hashable
from threading import Lock
from typing import TypeVar

from app.core.config import CATALOGO_CACHE_TTL

T = TypeVar("T")

_MAX_ENTRADAS = 512
_entradas: "OrderedDict[Hashable, tuple[float, object]]" = OrderedDict()
_lock = Lock()


def obter_ou_carregar(chave: Hashable, carregar: Callable[[], T], ttl: float | None = None) -> T:
    """Retorna o valor em cache ou chama `carregar`. Exceções não são cacheadas."""
    validade = CATALOGO_CACHE_TTL if ttl is None else ttl
    if validade <= 0:
        return carregar()

    agora = time.monotonic()
    with _lock:
        item = _entradas.get(chave)
        if item is not None and item[0] > agora:
            _entradas.move_to_end(chave)
            return item[1]  # type: ignore[return-value]

    valor = carregar()
    with _lock:
        _entradas[chave] = (agora + validade, valor)
        _entradas.move_to_end(chave)
        while len(_entradas) > _MAX_ENTRADAS:
            _entradas.popitem(last=False)
    return valor


def limpar() -> None:
    with _lock:
        _entradas.clear()
