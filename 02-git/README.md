# Módulo 2 · Versionamento com Git & GitHub

O ponto de partida da HumanGov: dois repositórios privados, um para a aplicação (`human-gov-application`) e outro para a infraestrutura (`human-gov-infrastructure`), e um fluxo de trabalho com dois desenvolvedores simulados.

## O que fiz

1. Criei os dois repositórios e configurei o Git (nome, e-mail e `main` como branch padrão).
2. Fiz uma prova de conceito na aplicação: uma página HTML simples, com commits de dois autores diferentes ("Software Developer 1" e "Software Developer 2").
3. Simulei uma mudança indesejada (`ed01caa`, "Changed header size.") e a desfiz com `git revert`, gerando o commit `931329c`, sem reescrever o histórico.
4. Publiquei a correção definitiva (`027a0c8`, "Fixed header size").

Histórico da prova de conceito: `1cd7bfc` First commit → `ed01caa` Changed header size → `931329c` Revert → `027a0c8` Fixed header size.

## Por que `revert` e não `reset`

Em um repositório compartilhado, `git reset` seguido de `push --force` apaga commits que outras pessoas já podem ter baixado. O `git revert` cria um commit novo que desfaz o anterior: o histórico fica completo e todo mundo continua sincronizado.

## Evidências

![Repositórios](../imagens/02-01-repositorios.png)

*Os repositórios da aplicação e da infraestrutura.*

![Histórico de commits](../imagens/02-02-historico-commits.png)

*Histórico da aplicação, com commits dos dois desenvolvedores.*

![Revert](../imagens/02-03-revert.png)

*O commit `931329c` desfazendo o `ed01caa`.*
