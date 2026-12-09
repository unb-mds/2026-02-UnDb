import { rotuloSemestre } from "@/lib/avaliacao-formulario";
import {
  descreverPonto,
  geometriaGrafico,
  rotuloSemestreCurto,
  type RecomendacaoPorSemestre,
} from "@/lib/recomendacao-semestre";

/**
 * RF30 (#323): evolução da recomendação por semestre. Uma única linha, na cor neutra de
 * destaque, sem cor de alerta, ícone de positivo ou negativo nem ranking (AC30-06). A
 * tabela abaixo é o equivalente em texto do gráfico, que fica oculto para leitores de
 * tela (AC30-07).
 */
function Grafico({ dados }: { dados: RecomendacaoPorSemestre }) {
  const g = geometriaGrafico(dados.pontos);
  // Com muitos semestres, só o primeiro e o último ganham rótulo, para não sobrepor.
  const rotular = (indice: number) => dados.pontos.length <= 4 || indice === 0 || indice === dados.pontos.length - 1;
  return <svg viewBox={`0 0 ${g.largura} ${g.altura}`} className="block h-auto w-full max-w-xl" aria-hidden="true" focusable="false" data-testid="grafico-semestre">
    {[0, 50, 100].map((valor) => {
      const y = g.base - (valor / 100) * (g.base - g.topo);
      return <g key={valor}>
        <line x1={44} x2={g.largura - 8} y1={y} y2={y} stroke="var(--border)" strokeWidth={1} />
        <text x={38} y={y + 4} fontSize={11} textAnchor="end" fill="var(--muted)">{valor}%</text>
      </g>;
    })}
    {g.trechos.map((trecho, indice) => <polyline key={indice} points={trecho.map((p) => `${p.x},${p.y}`).join(" ")} fill="none" stroke="var(--accent)" strokeWidth={2} />)}
    {g.trechos.flat().map((p) => <circle key={`${p.x}-${p.y}`} cx={p.x} cy={p.y} r={3} fill="var(--accent)" />)}
    {dados.pontos.map((ponto, indice) => <g key={ponto.semestre}>
      {ponto.dadosSuficientes
        ? <text x={g.xs[indice]} y={g.base - (ponto.recomenda / 100) * (g.base - g.topo) - 8} fontSize={11} textAnchor="middle" fill="var(--foreground)">{ponto.recomenda}%</text>
        : <text x={g.xs[indice]} y={g.base - 6} fontSize={10} textAnchor="middle" fill="var(--muted)">s/ dados</text>}
      {rotular(indice) && <text x={g.xs[indice]} y={g.altura - 14} fontSize={11} textAnchor="middle" fill="var(--ink-soft)">{rotuloSemestreCurto(ponto.semestre)}</text>}
    </g>)}
  </svg>;
}

export default function RecomendacaoPorSemestreSecao({ dados }: { dados: RecomendacaoPorSemestre | null }) {
  if (dados === null) {
    return <section aria-labelledby="semestres-titulo" className="border-t border-(--border) pt-6">
      <h2 id="semestres-titulo" className="text-lg font-semibold">Recomendação por semestre</h2>
      <p role="alert" className="mt-3 text-sm text-(--ink-soft)">Não foi possível carregar a recomendação por semestre. Recarregue a página para tentar novamente.</p>
    </section>;
  }
  if (dados.pontos.length === 0) return null;
  const algumSuficiente = dados.pontos.some((ponto) => ponto.dadosSuficientes);
  return <section aria-labelledby="semestres-titulo" className="flex min-w-0 flex-col gap-4 border-t border-(--border) pt-6">
    <div>
      <h2 id="semestres-titulo" className="text-lg font-semibold">Recomendação por semestre</h2>
      <p className="mt-2 max-w-2xl text-sm leading-relaxed text-(--ink-soft)">
        Percentual de quem recomenda, calculado só com as avaliações que informaram aquele semestre. Cada semestre precisa de pelo menos {dados.minimoAvaliacoes} avaliações para mostrar o valor. Avaliações sem semestre contam apenas no resultado geral.
      </p>
    </div>
    {algumSuficiente
      ? <Grafico dados={dados} />
      : <p className="text-sm text-(--muted)">Ainda nenhum semestre tem o mínimo de {dados.minimoAvaliacoes} avaliações com semestre informado.</p>}
    {/* Abaixo de sm cada linha vira um bloco empilhado, sem rolagem lateral (RNF08). */}
    <div className="table-scroll"><table className="min-w-0! max-sm:block" data-testid="tabela-semestre">
      <caption className="sr-only">Percentual de recomendação por semestre cursado</caption>
      <thead className="max-sm:sr-only"><tr><th scope="col">Semestre</th><th scope="col">Recomendação</th></tr></thead>
      <tbody className="max-sm:block">{dados.pontos.map((ponto) => <tr key={ponto.semestre} className="max-sm:block max-sm:border-b max-sm:border-(--border) max-sm:py-3 max-sm:last:border-b-0">
        <th scope="row" className="min-w-0! max-sm:block max-sm:border-0! max-sm:py-1!">{rotuloSemestre(ponto.semestre)}</th>
        <td className="[overflow-wrap:anywhere] max-sm:block max-sm:border-0! max-sm:py-1! max-sm:text-(--ink-soft)"><span className="sm:hidden">Recomendação: </span>{descreverPonto(ponto, dados.minimoAvaliacoes)}</td>
      </tr>)}</tbody>
    </table></div>
  </section>;
}
