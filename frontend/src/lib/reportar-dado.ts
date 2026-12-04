import { categorias } from "./services/solicitacoes";

/** Limite do campo `alvo` no formulário do RF25 e no backend. */
export const TAMANHO_MAXIMO_ALVO = 1000;

export type Categoria = keyof typeof categorias;
export type PreenchimentoContato = { categoria?: Categoria; alvo?: string };

function primeiro(valor: string | string[] | undefined) {
  return Array.isArray(valor) ? valor[0] : valor;
}

function ehCategoria(valor: string | undefined): valor is Categoria {
  return valor !== undefined && Object.hasOwn(categorias, valor);
}

/**
 * RF34: referência legível e estável da página reportada. Contém só dados
 * institucionais públicos da própria página, nada sobre quem reporta.
 */
export function alvoDaPagina(descricao: string, caminho: string) {
  return `${descricao} — ${caminho}`.slice(0, TAMANHO_MAXIMO_ALVO);
}

/** RF34: atalho para o formulário do RF25 com categoria e alvo pré-preenchidos. */
export function hrefReportarDado(alvo: string) {
  const query = new URLSearchParams({ categoria: "DADO_INCORRETO", alvo: alvo.slice(0, TAMANHO_MAXIMO_ALVO) });
  return `/contato?${query}#nova-solicitacao`;
}

/** Lê a querystring do `/contato`; valores desconhecidos são ignorados. */
export function lerPreenchimentoContato(params: Record<string, string | string[] | undefined>): PreenchimentoContato {
  const categoria = primeiro(params.categoria);
  const alvo = primeiro(params.alvo)?.trim().slice(0, TAMANHO_MAXIMO_ALVO);
  return {
    ...(ehCategoria(categoria) ? { categoria } : {}),
    ...(alvo ? { alvo } : {}),
  };
}
