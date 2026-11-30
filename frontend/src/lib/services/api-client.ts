import { ApiError, interpretarRetryAfter } from "./http-error";

/**
 * Base da API institucional pública (Issue #25) — sem autenticação, RF04.
 * No navegador, usa a URL pública definida no build. No servidor, permite
 * acessar a API pela rede interna do Compose; ver .env.example.
 */
const PUBLIC_API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function apiBaseUrl(): string {
  return typeof window === "undefined"
    ? process.env.API_INTERNAL_URL || PUBLIC_API_URL
    : PUBLIC_API_URL;
}

function buildQuery(params: Record<string, string | undefined>): string {
  const entries = Object.entries(params).filter(
    (entry): entry is [string, string] => entry[1] !== undefined && entry[1] !== "",
  );
  if (entries.length === 0) return "";
  return "?" + new URLSearchParams(entries).toString();
}

type OpcoesRequisicao = Pick<RequestInit, "signal" | "cache">;

/** `clienteOriginal`: user agent de quem pediu a página no SSR; o backend registra só a categoria. */
type OpcoesConsulta = OpcoesRequisicao & { clienteOriginal?: string | null };

async function request<T>(path: string, query: Record<string, string | undefined> = {}, opcoes: OpcoesConsulta = {}): Promise<T> {
  const url = `${apiBaseUrl()}${path}${buildQuery(query)}`;
  const { clienteOriginal, ...init } = opcoes;
  const headers = clienteOriginal ? { "X-UnDb-Cliente": clienteOriginal.slice(0, 512) } : undefined;
  const response = await fetch(url, { ...init, credentials: "include", ...(headers ? { headers } : {}) });

  if (!response.ok) {
    const detalhe = await response.json().catch(() => null);
    throw new ApiError(mensagemErro(detalhe?.detail), response.status, detalhe?.detail, interpretarRetryAfter(response.headers.get("Retry-After")));
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

async function post<TResponse, TBody>(path: string, body: TBody, opcoes: OpcoesRequisicao = {}, method: "POST" | "PATCH" = "POST"): Promise<TResponse> {
  const response = await fetch(`${apiBaseUrl()}${path}`, {
    ...opcoes,
    method,
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    const detalhe = await response.json().catch(() => null);
    const mensagem = mensagemErro(detalhe?.detail);
    throw new ApiError(mensagem, response.status, detalhe?.detail, interpretarRetryAfter(response.headers.get("Retry-After")));
  }

  if (response.status === 204) {
    return undefined as TResponse;
  }

  return response.json() as Promise<TResponse>;
}

async function patch<TResponse>(path: string, opcoes: OpcoesRequisicao = {}): Promise<TResponse> {
  return post<TResponse, undefined>(path, undefined, opcoes, "PATCH");
}

export type { OpcoesConsulta };
export const apiClient = { post, request, patch };

function mensagemErro(detalhe: unknown): string {
  if (typeof detalhe === "string") return detalhe;
  if (Array.isArray(detalhe)) {
    const mensagens = detalhe.flatMap((item) =>
      item && typeof item.msg === "string" ? [item.msg] : [],
    );
    if (mensagens.length) return mensagens.join(" ");
  }
  return "Não foi possível concluir a solicitação.";
}
