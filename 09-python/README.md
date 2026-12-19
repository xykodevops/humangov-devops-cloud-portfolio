# Módulo 9 · Python, Lambda e DynamoDB Streams

A aplicação tinha um bug: ao excluir um funcionário, o registro saía do DynamoDB, mas o documento dele continuava no S3. Corrigi com uma função acionada pela própria exclusão, sem alterar a aplicação.

## Arquitetura

```mermaid
flowchart LR
  A[app: excluir funcionário] --> D[(DynamoDB)]
  D -->|stream, só REMOVE| L[Lambda HumanGovDeleteFile]
  L -->|apaga o documento| S[(S3)]
  L --> C[CloudWatch Logs]
```

## O que fiz

1. Reproduzi o bug: registro excluído, tabela vazia e o PDF ainda no bucket.
2. Liguei o stream da tabela pelo Terraform.
3. Escrevi a função em Python com boto3, que lê o nome do arquivo no registro excluído e o apaga do S3.
4. Criei o gatilho com filtro: a função só é chamada em exclusões.
5. Testei pela aplicação: o documento novo sumiu do S3 segundos depois da exclusão.

No Terraform, bastaram duas linhas na tabela:

```hcl
stream_enabled   = true
stream_view_type = "NEW_AND_OLD_IMAGES"
```

## Decisões

- **Permissões mínimas.** A role lê só o stream da tabela da California e apaga só objetos do bucket dela.
- **Filtro no gatilho.** Cadastros e edições não acionam a função, o que evita execuções sem trabalho.
- **Bucket em variável de ambiente**, para o mesmo código servir a outros estados.
- **Leitura desde o início do stream** (`TRIM_HORIZON`), para não perder exclusões feitas enquanto o gatilho era criado.

## O que eu mudaria em produção

- Uma fila para as falhas (DLQ), com alarme.
- Versionamento no bucket, para recuperar um documento apagado por engano.
- Uma rotina para os documentos órfãos antigos: a função só trata as exclusões novas.
- A mesma função em todos os estados, criada pelo Terraform.

## Arquivos

- [`lambda/delete_file.py`](lambda/delete_file.py): a função.
- [`lambda/iam-policy.json`](lambda/iam-policy.json): as permissões da role.

Conta e sufixo do bucket foram trocados por `<account-id>` e `<suffix>`.

## Evidências

![Log da Lambda](../imagens/09-01-log-da-lambda.png)

*O CloudWatch registra o documento apagado.*

![PDF órfão](../imagens/09-02-pdf-orfao.png)

*O bug: antes e depois da exclusão, o arquivo continua no S3.*

![Arquivo apagado](../imagens/09-03-arquivo-apagado.png)

*Com a função, o arquivo novo sai do S3. O antigo ficou, porque foi excluído antes de ela existir.*
