/**
 * RF30 (#323): evolução do percentual de recomendação por semestre.
 * Uma única medida, a recomendação do RF13. Semestre abaixo do mínimo não tem valor
 * (AC30-05) e nada aqui classifica, ordena ou colore por desempenho (AC30-06).
 */

export type PontoSemestre =
  | { semestre: string; dadosSuficientes: false }
  | { semestre: string; dadosSuficientes: true; recomenda: number; totalAvaliacoes: number };

export interface RecomendacaoPorSemestre {
  minimoAvaliacoes: number;
  pontos: PontoSemestre[];
}

const FORMATO = /^[0-9]{4}\.[12]$/;

/** Valida o contrato de backend/app/schemas/avaliacao.py; nunca inventa valor ausente. */
export function lerRecomendacaoPorSemestre(wire: unknown): RecomendacaoPorSemestre {
  const erro = () => new Error("Resposta de recomendação por semestre incompatível com o contrato.");
  if (!wire || typeof wire !== "object") throw erro();
  const { minimo_avaliacoes: minimo, semestres } = wire as Record<string, unknown>;
  if (!Number.isInteger(minimo) || !Array.isArray(semestres)) throw erro();
  const pontos = semestres.map((item): PontoSemestre => {
    if (!item || typeof item !== "object") throw erro();
    const { semestre, dados_suficientes: suficiente, recomenda, total_avaliacoes: total } = item as Record<string, unknown>;
    if (typeof semestre !== "string" || !FORMATO.test(semestre)) throw erro();
    if (suficiente === false) return { semestre, dadosSuficientes: false };
    if (suficiente !== true || !Number.isInteger(recomenda) || (recomenda as number) < 0 || (recomenda as number) > 100 ||
        !Number.isInteger(total) || (total as number) < (minimo as number)) throw erro();
    return { semestre, dadosSuficientes: true, recomenda: recomenda as number, totalAvaliacoes: total as number };
  });
  return { minimoAvaliacoes: minimo as number, pontos };
}

export function rotuloSemestreCurto(semestre: string): string {
  return semestre.replace(".", "/");
}

export function descreverPonto(ponto: PontoSemestre, minimo: number): string {
  if (!ponto.dadosSuficientes) return `Dados insuficientes (mínimo de ${minimo} avaliações)`;
  const avaliacoes = ponto.totalAvaliacoes === 1 ? "avaliação" : "avaliações";
  return `${ponto.recomenda}% recomendam, com base em ${ponto.totalAvaliacoes} ${avaliacoes}`;
}

export interface GeometriaGrafico {
  largura: number;
  altura: number;
  topo: number;
  base: number;
  /** Posição horizontal de cada semestre, na ordem recebida. */
  xs: number[];
  /** Trechos de linha: só ligam semestres vizinhos que têm valor. */
  trechos: { x: number; y: number }[][];
}

/** Coordenadas do gráfico em um viewBox fixo; o SVG escala com a largura, sem rolagem. */
export function geometriaGrafico(pontos: PontoSemestre[]): GeometriaGrafico {
  // A margem esquerda abriga os rótulos do eixo (0%, 50%, 100%).
  const largura = 320, altura = 170, esquerda = 56, direita = 30, topo = 20, base = 132;
  const passo = pontos.length > 1 ? (largura - esquerda - direita) / (pontos.length - 1) : 0;
  const xs = pontos.map((_, indice) => (pontos.length > 1 ? esquerda + indice * passo : (esquerda + largura - direita) / 2));
  const trechos: { x: number; y: number }[][] = [];
  let atual: { x: number; y: number }[] = [];
  pontos.forEach((ponto, indice) => {
    if (!ponto.dadosSuficientes) {
      if (atual.length) trechos.push(atual);
      atual = [];
      return;
    }
    atual.push({ x: xs[indice], y: base - (ponto.recomenda / 100) * (base - topo) });
  });
  if (atual.length) trechos.push(atual);
  return { largura, altura, topo, base, xs, trechos };
}
