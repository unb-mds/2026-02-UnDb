"use client";

import { useEffect, useState } from "react";
import { aplicarTema, EVENTO_TEMA_ALTERADO, temaAtual, type Tema } from "@/lib/tema";

/**
 * Botão do cabeçalho que alterna entre o tema escuro e o claro. Mostra a lua no
 * tema escuro e o sol no claro; qual ícone aparece é decidido pelo CSS (classe
 * do <html>), então não pisca antes da hidratação.
 */
export default function AlternarTema() {
  // Antes de montar não sabemos o tema salvo: o servidor sempre renderiza o padrão.
  const [tema, setTema] = useState<Tema | null>(null);

  useEffect(() => {
    const sincronizar = () => setTema(temaAtual());
    sincronizar();
    window.addEventListener(EVENTO_TEMA_ALTERADO, sincronizar);
    return () => window.removeEventListener(EVENTO_TEMA_ALTERADO, sincronizar);
  }, []);

  const claro = tema === "claro";
  return (
    <button
      type="button"
      className="theme-toggle"
      aria-label="Modo claro"
      aria-pressed={tema === null ? undefined : claro}
      title={claro ? "Mudar para o modo escuro" : "Mudar para o modo claro"}
      onClick={() => aplicarTema(claro ? "escuro" : "claro")}
    >
      <svg className="icon theme-icon theme-icon-lua" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
        <path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11Z" />
      </svg>
      <svg className="icon theme-icon theme-icon-sol" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
        <circle cx="12" cy="12" r="4" />
        <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" />
      </svg>
    </button>
  );
}
