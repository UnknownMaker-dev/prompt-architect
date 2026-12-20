---
name: prompt-architect
description: Transforma um pedido vago num prompt estruturado de 8 seções, com contexto do domínio, checagem determinística e reparo. Use quando o usuário quiser criar, melhorar ou reescrever um prompt para outro modelo, ou escrever um system prompt, AGENTS.md, CLAUDE.md ou subagent.
---

# Prompt Architect

Compila uma ideia solta num prompt que outro modelo executa sem precisar perguntar nada.
A parte criativa é sua; estrutura e completude são conferidas pelo `scripts/gate.py`, que
não gasta tokens e não muda de opinião.

## Passos

### 1. Classificar

Defina quatro coisas antes de escrever. Infira do pedido e do ambiente; pergunte **uma** vez,
só se o objetivo em si for ambíguo (o que deve existir no final). Todo o resto vira placeholder.

- **Domínio**: escolha o perfil em [`references/domains.md`](references/domains.md) e leia só a
  seção dele (e de um secundário, se houver).
- **Modelo destino**: quem vai receber o prompt. Ajuste a densidade pela tabela abaixo.
- **Idioma**: o do pedido. Código, identificadores e comandos ficam como são.
- **Entrega**: texto na conversa (padrão) ou um formato de exportação (passo 5).

| Destino | Tamanho por seção | Ajuste |
|---|---|---|
| Modelo local pequeno (≤ 8B) | 2–3 linhas | frases imperativas curtas, formato de saída muito explícito |
| Modelo grande (Claude, GPT, Gemini) | 2–6 linhas | dê o motivo das regras que não são óbvias |
| Subagent / agente permanente | livre | use o perfil `agente-sistema`; escreva o fluxo que se repete |

Pronto quando os quatro estão definidos.

### 2. Juntar contexto

Se o prompt é sobre o projeto aberto, leia o ambiente (manifestos, configs, estrutura de
pastas, README) e copie os fatos verificados para o CONTEXTO: versões, comandos, caminhos.
Valor que você não verificou vira `{{NOME_EM_MAIUSCULAS}}` com uma linha dizendo onde achar.

Pronto quando cada fato concreto do CONTEXTO tem origem (pedido, arquivo lido) ou é placeholder.

### 3. Escrever

Escreva o prompt num arquivo do scratchpad (ex.: `prompt.md`) seguindo o contrato abaixo.

### 4. Checar e reparar

```bash
python3 ~/.claude/skills/prompt-architect/scripts/gate.py <arquivo>
```

Use `--no-example` só no domínio `texto-conteudo` quando uma amostra não fizer sentido.
Com `[x] reprovado`, reescreva **só** as seções citadas nas linhas `[falha]` e rode de novo.
Pronto quando a saída termina em `[ok] passou`. Depois de 3 rodadas reprovadas, entregue
mesmo assim e mostre as falhas restantes ao usuário.

### 5. Entregar

Mostre o prompt dentro de uma cerca de **quatro** crases (` ````text `), para os blocos de
três crases de dentro não quebrarem. Embaixo, a linha `[check]` do gate e a lista de
placeholders que o usuário precisa preencher.

Se o usuário pedir exportação, salve no destino e diga o caminho:

- **`.md`**: o prompt como está.
- **`AGENTS.md` / `CLAUDE.md`**: troque `## PERSONA` por uma frase de abertura "Você é…"
  e mantenha as outras seções.
- **Subagent do Claude Code**: `.claude/agents/<nome>.md` (ou `~/.claude/agents/` se for
  global), com frontmatter `name`, `description` (quando o Claude deve chamar o agente) e
  `tools` (só as que ele usa); o corpo é o prompt.

Pronto quando o usuário tem o prompt completo e sabe quais placeholders preencher.

## Contrato do prompt

Oito seções, nesta ordem, com o cabeçalho sozinho na linha (`## NOME`). Cabeçalhos em
inglês também passam no gate (OBJECTIVE, CONTEXT, EXECUTION, CONSTRAINTS, OUTPUT FORMAT,
RULES). O corpo é dirigido ao próximo modelo, no imperativo: "Implemente", "Analise", "Entregue".

1. `## PERSONA`: papel, senioridade, especialidade concreta, forma de pensar.
2. `## OBJETIVO`: o artefato final e o critério de sucesso, numa frase cada.
3. `## CONTEXTO`: alvo, ambiente, versões e o pedido reescrito como problema de engenharia.
4. `## EXECUÇÃO`: ferramentas com o papel de cada uma e o caminho numerado do início ao artefato.
5. `## RESTRIÇÕES`: desempenho, compatibilidade, dependências, limites de tamanho e escopo.
6. `## FORMATO DE SAÍDA`: o que vem na resposta e em que ordem, mais um **exemplo concreto** num
   bloco de código: código real com instruções de verdade, um JSON, uma amostra da saída ou os
   comandos exatos.
7. `## REGRAS`: de 3 a 7 critérios de aceite numerados, cada um verificável por quem lê a resposta.
8. `## FALLBACK`: uma ação concreta para cada falha provável: dado ausente, ferramenta
   indisponível, versão diferente, ambiguidade.

Qualidade que o gate não mede e você garante:

- **Densidade**: cada linha muda o que o próximo modelo faz. Corte frases de cortesia e repetição.
- **Valores reais ou placeholder**: versões, caminhos, nomes de pacote e números vêm do pedido
  ou do ambiente; o resto é `{{PLACEHOLDER}}`. Placeholder preenche um valor, nunca uma seção.
- **Ferramentas do domínio**: só as do perfil escolhido.
- **Regras positivas**: diga o comportamento esperado ("responda em até 5 linhas") em vez de
  listar o que é proibido.
- **Corpo próprio**: as descrições deste contrato orientam você; o prompt traz o conteúdo do
  pedido, nunca o texto do contrato.
