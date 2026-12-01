"""Cache em memória com validade (TTL), por processo, usado pelos GETs públicos."""

import time
from collections import OrderedDict
from collections.abc import Callable, Hashable
from threading import Lock
from typing import TypeVar

T = TypeVar("T")


class CacheTTL:
    def __init__(self, ttl_padrao: Callable[[], float], max_entradas: int = 512) -> None:
        self._ttl_padrao = ttl_padrao
        self._max_entradas = max_entradas
        self._entradas: "OrderedDict[Hashable, tuple[float, object]]" = OrderedDict()
        self._lock = Lock()

    def obter_ou_carregar(
        self, chave: Hashable, carregar: Callable[[], T], ttl: float | None = None
    ) -> T:
        """Retorna o valor em cache ou chama `carregar`. Exceções não são cacheadas."""
        validade = self._ttl_padrao() if ttl is None else ttl
        if validade <= 0:
            return carregar()

        agora = time.monotonic()
        with self._lock:
            item = self._entradas.get(chave)
            if item is not None and item[0] > agora:
                self._entradas.move_to_end(chave)
                return item[1]  # type: ignore[return-value]

        valor = carregar()
        with self._lock:
            self._entradas[chave] = (agora + validade, valor)
            self._entradas.move_to_end(chave)
            while len(self._entradas) > self._max_entradas:
                self._entradas.popitem(last=False)
        return valor

    def limpar(self) -> None:
        with self._lock:
            self._entradas.clear()
