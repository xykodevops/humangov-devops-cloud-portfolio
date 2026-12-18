# Módulo 8 · Monitoramento, logging e observabilidade

A HumanGov em containers no EKS, com um teste sintético por estado e alertas que chegam ao time de SRE no Slack.

## Arquitetura

- **Aplicação:** Flask + Gunicorn numa imagem Docker publicada no ECR ([`app/`](app/)).
- **Kubernetes (EKS):** por estado, um Deployment da aplicação, um Nginx como proxy reverso (configurado por ConfigMap) e os Services ([`k8s/`](k8s/)).
- **Entrada:** um Ingress com o AWS Load Balancer Controller cria um ALB com HTTPS (certificado do ACM) e um host por estado.
- **Dados:** uma tabela DynamoDB e um bucket S3 por estado ([`terraform/main.tf`](terraform/main.tf)). A aplicação acessa os dois por uma service account ligada a uma IAM role (IRSA), sem chave no container.
- **Observabilidade:** um canary do CloudWatch Synthetics por estado → alarme do CloudWatch → tópico SNS → Amazon Q Developer in chat applications → canal `#sre-team` no Slack.

## O que fiz

1. Reconstruí o ambiente do zero: a imagem da aplicação usada no curso não estava mais disponível, então escrevi uma aplicação Flask própria, compatível com as mesmas variáveis (`AWS_BUCKET`, `AWS_DYNAMODB_TABLE`, `AWS_REGION`, `US_STATE`), com rota `/health`.
2. Criei o cluster, o OIDC, as service accounts e o Load Balancer Controller, e apliquei os manifestos dos estados California e Florida.
3. Configurei os canaries, os alarmes, o tópico SNS e a integração do Amazon Q com o Slack (pelo console).
4. Testei o caminho completo: a mensagem de teste do Amazon Q e, depois, o alarme real do canary da California chegando ao canal.
5. Destruí cluster, canaries, alarmes, tópico, integração e ALB no fim.

## Arquivos

- [`app/`](app/): `humangov.py`, `Dockerfile`, `requirements.txt`.
- [`k8s/`](k8s/): manifestos de California e Florida e o Ingress.
- [`terraform/main.tf`](terraform/main.tf): DynamoDB e S3 por estado.

Conta, sufixos de bucket, certificado e domínio foram trocados por `<account-id>`, `<suffix>`, `<certificate-id>` e `example.com`.

## Evidências

![Canary com falha](../imagens/08-01-canary-falhou.png)

*Synthetics: o canary da California falhou e o da Florida passou.*

![Alarme no Slack](../imagens/08-02-alarme-no-slack.png)

*O alarme do CloudWatch no canal `#sre-team`, via Amazon Q.*

![Canaries recuperados](../imagens/08-03-canaries-recuperados.png)

*Os dois canaries passando de novo.*
