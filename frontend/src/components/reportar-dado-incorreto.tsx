import Link from "next/link";
import Icone from "@/components/icone";
import { alvoDaPagina, hrefReportarDado } from "@/lib/reportar-dado";

/** RF34: abre o canal do RF25 já com `DADO_INCORRETO` e a referência da página. */
export default function ReportarDadoIncorreto({ descricao, caminho }: { descricao: string; caminho: string }) {
  return (
    <p className="text-sm text-(--ink-soft)">
      Encontrou nome, código ou unidade errados?{" "}
      <Link className="link inline-flex items-center gap-1" href={hrefReportarDado(alvoDaPagina(descricao, caminho))} prefetch={false}>
        <Icone nome="info" pequeno /> Reportar dado incorreto
      </Link>
    </p>
  );
}
