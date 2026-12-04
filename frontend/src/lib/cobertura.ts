// RF32: painel público de cobertura. Só agregados; nada de ranking nem de destaque.

export type IndicadorCobertura = { total: number; comMinimo: number; percentual: number | null };
export type CoberturaUnidade = { codigo: string; nome: string; professores: IndicadorCobertura; disciplinas: IndicadorCobertura };
export type PainelCobertura = {
  minimoAvaliacoes: number;
  atualizadoEm: Date;
  professores: IndicadorCobertura;
  disciplinas: IndicadorCobertura;
  unidades: CoberturaUnidade[];
};

const objeto = (v: unknown): v is Record<string, unknown> => !!v && typeof v === "object" && !Array.isArray(v);
const inteiro = (v: unknown): v is number => typeof v === "number" && Number.isSafeInteger(v) && v >= 0;

function lerIndicador(v: unknown): IndicadorCobertura {
  if (!objeto(v) || !inteiro(v.total) || !inteiro(v.com_minimo) || v.com_minimo > v.total) throw new Error("Indicador de cobertura inválido.");
  const percentual = v.percentual;
  if (percentual !== null && (typeof percentual !== "number" || !Number.isFinite(percentual) || percentual < 0 || percentual > 100)) throw new Error("Percentual de cobertura inválido.");
  if ((percentual === null) !== (v.total === 0)) throw new Error("Percentual de cobertura inconsistente.");
  return { total: v.total, comMinimo: v.com_minimo, percentual };
}

/** Valida a resposta de `GET /api/cobertura`. A ordem alfabética é refeita aqui, nunca por cobertura (AC32-02). */
export function lerCobertura(v: unknown): PainelCobertura {
  if (!objeto(v) || !inteiro(v.minimo_avaliacoes) || v.minimo_avaliacoes < 1 || typeof v.atualizado_em !== "string" || !Array.isArray(v.unidades)) throw new Error("Resposta de cobertura inválida.");
  const atualizadoEm = new Date(v.atualizado_em);
  if (Number.isNaN(atualizadoEm.getTime())) throw new Error("Data de atualização inválida.");
  const unidades = v.unidades.map(u => {
    if (!objeto(u) || typeof u.codigo !== "string" || !u.codigo || typeof u.nome !== "string" || !u.nome) throw new Error("Unidade de cobertura inválida.");
    return { codigo: u.codigo, nome: u.nome, professores: lerIndicador(u.professores), disciplinas: lerIndicador(u.disciplinas) };
  });
  unidades.sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR", { sensitivity: "base" }) || a.codigo.localeCompare(b.codigo));
  return { minimoAvaliacoes: v.minimo_avaliacoes, atualizadoEm, professores: lerIndicador(v.professores), disciplinas: lerIndicador(v.disciplinas), unidades };
}

export function formatarPercentual(percentual: number | null): string {
  if (percentual === null) return "—";
  return `${percentual.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 })}%`;
}

/** Texto completo, também usado como equivalente textual da barra (AC32-04). Nunca cita quem ficou abaixo do mínimo (AC32-05). */
export function descreverIndicador(indicador: IndicadorCobertura, singular: string, plural: string): string {
  if (indicador.total === 0) return `Sem ${plural} no catálogo`;
  const nome = indicador.total === 1 ? singular : plural;
  return `${indicador.comMinimo} de ${indicador.total} ${nome} (${formatarPercentual(indicador.percentual)})`;
}

export function formatarAtualizacao(data: Date): string {
  return data.toLocaleString("pt-BR", { timeZone: "America/Sao_Paulo", day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" });
}
