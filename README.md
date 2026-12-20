# prompt-architect

Skill para o [Claude Code](https://claude.com/claude-code) que transforma um pedido vago num
prompt estruturado de 8 seções, pronto para outro modelo executar sem precisar perguntar nada.

A parte criativa fica com o Claude; estrutura e completude são conferidas por um script
determinístico (`scripts/gate.py`), que não gasta tokens e não muda de opinião.

## O que ela faz

1. **Classifica** o pedido: domínio, modelo destino, idioma e forma de entrega.
2. **Junta contexto** do projeto aberto (manifestos, configs, README). O que não foi verificado
   vira `{{PLACEHOLDER}}`.
3. **Escreve** o prompt seguindo o contrato de 8 seções:
   `PERSONA`, `OBJETIVO`, `CONTEXTO`, `EXECUÇÃO`, `RESTRIÇÕES`, `FORMATO DE SAÍDA`, `REGRAS`, `FALLBACK`.
4. **Checa e repara** com o `gate.py` até sair `[ok] passou`.
5. **Entrega** na conversa ou exporta como `.md`, `AGENTS.md`, `CLAUDE.md` ou subagent do Claude Code.

Perfis de domínio prontos em [`references/domains.md`](references/domains.md): código geral,
frontend, backend/API, dados e scripts, Minecraft Bedrock, Project Zomboid, texto e conteúdo,
pesquisa e análise, e agente/system prompt.

## Instalação

```bash
git clone https://github.com/UnknownMaker-dev/prompt-architect ~/.claude/skills/prompt-architect
```

Depois é só pedir ao Claude Code algo como "melhora esse prompt para o Gemini" ou
"escreve um subagent que revisa PRs"; a skill é acionada sozinha.

## Usando o gate sozinho

Requer Python 3.9+ e nenhuma dependência externa.

```bash
python3 scripts/gate.py prompt.md            # saída legível
python3 scripts/gate.py prompt.md --json     # saída em JSON
python3 scripts/gate.py - < prompt.md        # lê do stdin
python3 scripts/gate.py prompt.md --no-example  # não exige bloco de exemplo
```

Sai com código `0` quando o prompt passa e `1` quando falha. O que ele confere:

- as 8 seções presentes, sem repetição e na ordem (cabeçalhos em português ou inglês);
- nenhuma seção vazia;
- `REGRAS` com 3 a 7 critérios numerados;
- blocos de código fechados e pelo menos um exemplo concreto;
- ausência de stubs (`TODO`, `your code here`, `...`);
- lista dos `{{PLACEHOLDERS}}` que o usuário precisa preencher.

```text
[check] 8/8 seções · cercas ok · exemplo sim · regras 5 · placeholders: MC_VERSION
[ok] passou
```

## Estrutura

```text
prompt-architect/
├── SKILL.md              # instruções da skill (lidas pelo Claude)
├── references/
│   └── domains.md        # perfis de domínio
└── scripts/
    └── gate.py           # checagem determinística
```
