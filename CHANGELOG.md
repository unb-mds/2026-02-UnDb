# Histórico de mudanças

O histórico abaixo resume versões do código. Notas detalhadas distinguem publicação,
preparação e verificações operacionais. As datas de disponibilização são as do GitHub Releases.

## 2.1.0

- Painel público de cobertura (RF32): quantos professores e disciplinas têm pelo menos
  3 avaliações, no total e por unidade, sem ranking nem critérios.
- Atalho "Reportar dado incorreto" (RF34) nos perfis.
- Modo claro, menos consultas no catálogo e na comparação, cache curto nas leituras
  públicas e categoria do cliente nos logs (já publicados por hotfix após a 2.0.0).
- Decisões e estudos do RF28 a RF36; sem migração nova.

[Notas e implantação](docs/releases/2.1.0.md).

## 1.7.0 — candidata

- Recuperação de senha por link temporário, uso único e invalidação de sessões.
- Metadados específicos, canonical, Open Graph/Twitter, robots e sitemap dividido.
- Descoberta do catálogo por links HTML e paginação, preservando filtros da busca.
- Telas atuais de conta, confirmação, sucesso, 404 e moderação; destaques mais discretos.
- Nomes completos da equipe, foto e LinkedIn atualizados de Tiago.
- Avaliação documental de autocompletar/tolerância a erros, sem ativar a proposta.

[Notas, verificações e implantação](docs/releases/1.7.0.md).

## 1.6.0

- Moderação assistida por IA e ajustes de identidades e conta.
- Versão publicada no GitHub; a candidata 1.7.0 parte desse histórico de main.

[Release publicada](https://github.com/unb-mds/2026-02-UnDb/releases/tag/v1.6.0).

## 1.5.0

- Identidade híbrida: perfil institucional prioritário e fallback por nome completo + unidade.
- Promoção posterior para perfil e reavaliação seletiva sem perder avaliações.
- Consolidação com menos consultas, progresso salvo por grupo e retomada.
- Ajustes visuais de cartões, busca, navegação e transições da PR #233.
- Nova migration e permissões; consolidação de dados continua sendo etapa administrativa.

[Notas e implantação](docs/releases/1.5.0.md).

## 1.4.0

- Nova direção visual azul e verde, home e layouts amplos e responsivos.
- Destaques por volume de avaliações, seleção de professor por cartão e perfil preservado.
- Página Sobre, fotos e redes da equipe, moderação condicionada à autorização.
- Correções de navegação e testes de interface e integração PostgreSQL.
- Documentação e README reorganizados.

[Notas e implantação](docs/releases/1.4.0.md).

## 1.3.1

- Correção dos períodos de verão nos perfis institucionais do SIGAA.

[Registro do hotfix](docs/releases/1.3.1.md).

## 1.3.0

- Associação institucional de professores, fila de identidades e revisão com permissão específica.
- Reconciliação com preservação de referências e proteção contra colisões.

[Notas](docs/releases/1.3.0.md).

## 1.2.0

- Identidade visual, catálogo, perfis e critérios responsivos.
- Evolução de comentários, denúncias, moderação e operação do SIGAA.

[Notas](docs/releases/1.2.0.md).

## 1.1.0

- Publicação da aplicação e evolução das jornadas de consulta e avaliação.

[Notas](docs/releases/1.1.0.md).

## 1.0.0

- Primeira entrega de consulta, comparação e avaliação estruturada com importação manual do SIGAA.

[Notas](docs/releases/1.0.0.md).
