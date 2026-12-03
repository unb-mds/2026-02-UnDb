import Image from "next/image";
import LinkModeracao from "./link-moderacao";
import Link from "next/link";

export default function Rodape() {
  return <footer className="footer"><div className="container footer-inner">
    <div className="footer-brand">
      <Image src="/brand/undb-logo.png" alt="UnDb" width={600} height={201} className="logo-tema-escuro" />
      <Image src="/brand/undb-logo-escuro.png" alt="UnDb" width={600} height={201} className="logo-tema-claro" />
      <p>Experiências compartilhadas. Escolhas mais informadas.</p>
    </div>
    <nav aria-label="Navegação do rodapé"><Link href="/professores">Professores</Link><Link href="/disciplinas">Disciplinas</Link><Link href="/departamentos">Unidades acadêmicas</Link><Link href="/cobertura">Cobertura da base</Link><Link href="/sobre">Sobre o UnDb</Link><Link href="/contato">Contato e solicitações</Link><Link href="/privacidade">Política de Privacidade</Link><Link href="/termos-de-uso">Termos de Uso</Link><Link href="/atendimento">Atendimento da equipe</Link><LinkModeracao /></nav>
    <p>UnDb · Feito por estudantes para estudantes · Sem fins lucrativos · Dados institucionais públicos do SIGAA</p>
  </div></footer>;
}
