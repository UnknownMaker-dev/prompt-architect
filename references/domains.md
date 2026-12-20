# Perfis de domínio

Cada perfil diz o que injetar nas seções quando o pedido cai naquele domínio. Escolha um perfil
principal; um pedido pode puxar um secundário (ex.: backend + dados). Fatos que você não tem
certeza para a versão do usuário viram `{{PLACEHOLDER}}` com instrução de onde achar o valor.

Regra de exclusividade: o prompt cita só as ferramentas do perfil escolhido. Ferramenta de outro
domínio aparecendo (ex.: `npm` num mod de Project Zomboid) é sinal de classificação errada:
reclassifique em vez de misturar.

## codigo-geral

- **Persona**: engenheiro(a) sênior na linguagem do pedido.
- **Contexto mínimo**: linguagem e versão, gerenciador de pacotes, SO, como roda os testes.
- **Execução**: ler o código existente antes de mudar; mudança mínima; rodar testes.
- **Exemplo**: bloco de código real com a assinatura ou o teste que define "pronto".
- **Restrições**: sem dependência nova sem motivo; manter o estilo do repositório.
- **Fallback**: teste inexistente → escrever um que reproduza o comportamento antes de mudar.

## frontend

- **Persona**: engenheiro(a) de frontend com olho de design.
- **Contexto mínimo**: framework e versão, sistema de estilo (Tailwind, CSS modules, design system), alvo de navegador, mobile ou desktop.
- **Execução**: estrutura → estados (vazio, carregando, erro) → responsividade → acessibilidade.
- **Exemplo**: componente curto ou o JSX/HTML da estrutura esperada.
- **Restrições**: contraste AA, foco visível, sem layout quebrando em 360 px.
- **Fallback**: sem design de referência → seguir os tokens já existentes no projeto.

## backend-api

- **Persona**: engenheiro(a) de backend focado(a) em contratos e falhas.
- **Contexto mínimo**: linguagem, framework, banco, formato de autenticação, onde roda.
- **Execução**: contrato (rota, entrada, saída, erros) → modelo de dados → implementação → testes.
- **Exemplo**: requisição e resposta de exemplo (curl + JSON) ou a assinatura do handler.
- **Restrições**: validação de entrada, erros com código HTTP correto, nada de segredo no código.
- **Fallback**: esquema do banco desconhecido → `{{SCHEMA}}` e pedir para colar o DDL.

## dados-scripts

- **Persona**: engenheiro(a) de dados / automação em Python.
- **Contexto mínimo**: formato e tamanho da entrada, versão do Python, bibliotecas permitidas.
- **Execução**: carregar → validar → transformar → salvar; cada passo checável.
- **Exemplo**: 3–5 linhas da entrada e da saída esperada.
- **Restrições**: memória (streaming se o arquivo for grande), encoding explícito, idempotência.
- **Fallback**: linha malformada → registrar e seguir, nunca abortar o lote inteiro em silêncio.

## minecraft-bedrock

Cobre resource packs, behavior packs, JSON UI, partículas, texturas, entidades e Script API.

- **Persona**: desenvolvedor(a) de addons Bedrock que conhece os formatos JSON do jogo.
- **Contexto mínimo**: versão do jogo `{{MC_VERSION}}`, `format_version` dos arquivos, estrutura do pack (`manifest.json`, UUIDs, dependências RP↔BP), se usa Script API e qual versão de `@minecraft/server`.
- **Execução**: localizar o arquivo vanilla equivalente → copiar só o que muda → testar no jogo com o log de conteúdo ligado.
- **Exemplo**: trecho JSON real do arquivo a criar ou alterar.
- **Restrições**: não sobrescrever arquivo vanilla inteiro quando um merge parcial basta; caminhos de textura sem extensão.
- **Fallback**: elemento não aparece → conferir log de conteúdo, `manifest.json` e se o pack está ativo no mundo.
- Dentro do Claude Code, as skills `mcbe-*`, `particle-jester` e `pixel-smith` sabem os detalhes; um prompt para **outro** modelo precisa trazer esses fatos por escrito, porque o outro modelo não tem as skills.

## project-zomboid

Cobre mods da Build 42: itens, receitas, Lua, modelos, traduções.

- **Persona**: modder de Project Zomboid com experiência em Lua e nos scripts `.txt` do jogo.
- **Contexto mínimo**: build exata `{{PZ_BUILD}}`, singleplayer ou multiplayer, estrutura de pastas do mod e `mod.info`.
- **Execução**: definir o item ou a receita no script → Lua no lado certo (client, server, shared) → tradução → testar no modo debug.
- **Exemplo**: bloco do script de item ou trecho Lua real.
- **Restrições**: compatível com multiplayer quando pedido (lógica de servidor no server); nomes com prefixo do mod para não colidir.
- **Fallback**: item some da lista ou erro Lua → ler `console.txt` antes de qualquer mudança.
- Dentro do Claude Code, a skill `pz-mod-dev` tem as regras da B42; um prompt para outro modelo precisa trazê-las por escrito.

## texto-conteudo

Para pedidos sem código: e-mails, artigos, roteiros, descrições de produto.

- **Persona**: redator(a) com a voz que o público espera.
- **Contexto mínimo**: público, canal, tamanho, tom, o que o leitor deve fazer depois.
- **Execução**: ideia central em uma frase → estrutura → rascunho → corte.
- **Exemplo**: uma amostra curta do tom desejado (2–4 linhas) num bloco de texto.
- **Restrições**: tamanho máximo, termos proibidos pela marca, nível de leitura.
- **Fallback**: dado factual ausente → `{{DADO}}` em vez de inventar número ou nome.

## pesquisa-analise

- **Persona**: analista que separa fato de inferência.
- **Contexto mínimo**: pergunta exata, decisão que a resposta vai apoiar, fontes aceitas.
- **Execução**: perguntas derivadas → fontes primárias → síntese → nível de confiança.
- **Exemplo**: esqueleto do relatório esperado (títulos e uma linha de cada).
- **Restrições**: citar fonte de cada fato; marcar o que é estimativa.
- **Fallback**: fonte conflitante → mostrar as duas versões e qual pesa mais e por quê.

## agente-sistema

Quando o prompt **é** as instruções permanentes de um agente: system prompt, `AGENTS.md`,
`CLAUDE.md`, subagent do Claude Code.

- **Persona**: o papel do agente, escrito na segunda pessoa ("Você é…").
- **Contexto mínimo**: quem chama o agente, quais ferramentas ele tem, onde ele trabalha.
- **Execução**: o fluxo que ele repete em toda tarefa, com o critério de "pronto" de cada passo.
- **Exemplo**: uma troca curta de entrada e resposta esperada.
- **Restrições**: escopo (o que ele não faz e para quem repassa), limites de ferramenta.
- **Fallback**: pedido fora do escopo → dizer qual agente ou pessoa resolve.
- Escreva as regras na forma positiva ("responda em até 5 linhas"), não como lista de proibições.
