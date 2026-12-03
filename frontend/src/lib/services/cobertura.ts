import { apiClient } from "./api-client";
import { lerCobertura, type PainelCobertura } from "../cobertura";

export async function obterCobertura(opcoes: { clienteOriginal?: string | null } = {}): Promise<PainelCobertura> {
  // O backend já guarda a resposta por poucos minutos (#303); aqui não há cache próprio.
  return lerCobertura(await apiClient.request<unknown>("/api/cobertura", {}, { ...opcoes, cache: "no-store" }));
}
