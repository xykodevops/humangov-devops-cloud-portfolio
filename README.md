# HumanGov · DevOps na AWS, do Git à observabilidade

![HumanGov: do Git à observabilidade, um projeto por estação](imagens/capa.png)

*DevOps Cloud case study: a multi-tenant SaaS for US state governments on AWS — Git workflow, Terraform modules with remote state, Ansible configuration management, containers on ECS Fargate and EKS, a CI/CD pipeline with manual approval, an event-driven Lambda, and synthetic monitoring with ChatOps alerts.*

**Artigo:** [HumanGov: um SaaS multiestado na AWS, do Git à observabilidade](https://medium.com/@xyko/humangov-um-saas-multiestado-na-aws-do-git-%C3%A0-observabilidade-10ed662e8f7b)

**Papel:** DevOps Engineer · **Stack:** AWS · Terraform · Ansible · Git/GitHub · Docker · ECS Fargate · Kubernetes (EKS) · CodePipeline · Lambda · Python · CloudWatch Synthetics · SNS · Amazon Q · Slack

> Construí, módulo a módulo, a plataforma de uma aplicação SaaS fictícia para governos estaduais dos EUA: versionamento com Git, infraestrutura como código com Terraform (um ambiente isolado por estado), configuração e deploy com Ansible, containers no ECS Fargate, a aplicação no EKS com entrega contínua, uma função serverless e, por fim, monitoramento sintético com alertas no Slack. Tudo criado do zero e destruído depois do uso.

## O problema

A **HumanGov** é um software como serviço que cada governo estadual usa para cadastrar seus funcionários. A regra de negócio é o isolamento: cada estado tem a sua própria instância, a sua tabela de dados e o seu bucket de documentos, sem nada compartilhado entre estados.

O desafio de DevOps era tornar isso repetível. Adicionar um estado novo não podia significar refazer tudo à mão: tinha de ser uma linha de configuração.

## A arquitetura

![Arquitetura da HumanGov: entrega, aplicação no EKS e observabilidade](imagens/arquitetura.png)

*Visão consolidada: cada parte foi construída e testada no seu módulo. O monitoramento do Mód. 8 rodou em um cluster próprio, antes do pipeline.*

- **Entrega:** um push no GitHub dispara build, testes, staging, aprovação manual e produção.
- **Aplicação:** containers no EKS, atrás de um único load balancer com HTTPS e um endereço por estado.
- **Dados:** uma tabela no DynamoDB e um bucket no S3 por estado, criados pelo Terraform.
- **Observabilidade:** um canary por estado, com alarme no Slack.

## O que eu fiz

| Módulo | Entrega | Pasta |
|---|---|---|
| 1 · Fundamentos de DevOps | Base conceitual dos módulos seguintes (módulo teórico, sem projeto prático) | — |
| 2 · Git & GitHub | Repositórios da aplicação e da infraestrutura, fluxo de commits de dois desenvolvedores e reversão de uma mudança com `git revert` | [`02-git/`](02-git/) |
| 3 · Terraform | Módulo reutilizável por estado (EC2, security group, DynamoDB, S3) com `for_each`, state remoto no S3 e lock no DynamoDB | [`03-terraform/`](03-terraform/) |
| 4 · Ansible | IAM role por estado, inventário do Ansible gerado pelo próprio Terraform e uma role que instala e publica a aplicação (Nginx + Gunicorn) | [`04-ansible/`](04-ansible/) |
| 5 · Docker | Aplicação e Nginx em imagens Docker publicadas no ECR; serviço no ECS Fargate com 2 tasks atrás de um ALB | [`05-docker/`](05-docker/) |
| 6 · Kubernetes | Cluster EKS com dois estados atrás de um único ALB, HTTPS no domínio próprio (ACM e Route 53) e IAM role por service account | [`06-kubernetes/`](06-kubernetes/) |
| 7 · CI/CD | Pipeline de 6 etapas no CodePipeline: cada push no GitHub passa por build, testes, staging e aprovação manual antes da produção | [`07-cicd/`](07-cicd/) |
| 8 · Observabilidade | Aplicação em containers no EKS, um canary do CloudWatch Synthetics por estado, alarme → SNS → Amazon Q → Slack | [`08-observability/`](08-observability/) |
| 9 · Python | Lambda acionada pelo DynamoDB Streams que apaga do S3 o documento de um funcionário excluído | [`09-python/`](09-python/) |

> **Status (18/12/2026):** os 9 módulos estão concluídos. O Mód. 8 foi feito antes dos 5–7, por isso já usava containers e EKS.

## Resultados

- **Um estado novo = uma linha.** A lista `states` no `variables.tf` decide quantos ambientes existem; o Mód. 4 subiu de 1 para 3 estados (California, Florida, Nevada) só mudando essa lista.
- **15 recursos no Mód. 3 e 27 no Mód. 4**, criados e destruídos por completo, sem sobras na conta além do bucket de state e da tabela de lock.
- **Deploy repetível:** o mesmo playbook rodou de novo depois da entrada de dois estados novos, configurando os servidores novos sem refazer o resto.
- **De servidores para containers:** no Mód. 5 a mesma aplicação passou a rodar em 2 tasks no Fargate, em duas zonas de disponibilidade, e o Terraform caiu de 9 para 3 recursos por estado.
- **Dois estados, um load balancer:** no Mód. 6, a Florida entrou no EKS com um item na lista do Terraform, um manifesto e uma regra no Ingress, sem alterar a California.
- **Do push à produção com uma aprovação:** no Mód. 7, um erro proposital foi barrado no teste e não chegou nem ao staging; a correção com `git revert` foi até a produção pelo mesmo caminho.
- **Um bug da aplicação corrigido sem mexer nela:** no Mód. 9, a Lambda passou a apagar os documentos que ficavam órfãos no S3.
- **Isolamento por estado:** cada aplicação grava na tabela do seu estado; a contagem de itens por tabela mostra isso no print do Mód. 4.
- **Falha detectada e avisada:** o canary da California falhou, o alarme chegou ao canal `#sre-team` no Slack e, em seguida, os dois canaries voltaram a passar.

## Evidências

Prints do trabalho real, com número de conta, IDs de recursos, IPs e endereços públicos cobertos. Os recursos foram destruídos ao fim de cada módulo ou, no caso do cluster dos Mód. 6, 7 e 9, depois do último deles.

| Módulo | O que mostra | Print |
|---|---|---|
| 2 | Histórico de commits e o `git revert` | ![Revert](imagens/02-03-revert.png) |
| 3 | Três estados provisionados pelo mesmo módulo | ![EC2 por estado](imagens/03-01-ec2-por-estado.png) |
| 4 | A aplicação publicada pelo Ansible no estado de Nevada | ![App Nevada](imagens/04-04-app-nevada.png) |
| 5 | O serviço no ECS Fargate com 2 de 2 tasks em execução | ![Serviço ECS](imagens/05-02-servico-ecs.png) |
| 6 | Pods, services e o Ingress com um host por estado | ![Kubernetes](imagens/06-05-pods-services-ingress.png) |
| 7 | O pipeline com as 6 etapas concluídas | ![Pipeline](imagens/07-01-pipeline-6-etapas.png) |
| 8 | O alarme do canary chegando ao Slack | ![Alarme no Slack](imagens/08-02-alarme-no-slack.png) |
| 9 | O log da Lambda depois de apagar o documento | ![Log da Lambda](imagens/09-01-log-da-lambda.png) |

Os demais prints estão no README de cada módulo.

## Como trabalhei

- **Tudo como código, tudo destruído no fim.** Os módulos com infraestrutura terminam com a destruição dos recursos e a conferência de que nada ficou cobrando. Um budget mensal com alertas acompanha a conta.
- **Usuário IAM próprio com MFA** a partir do Mód. 2, em vez da conta root.
- **Logs de cada execução** gravados com `tee`, para servir de evidência e de diagnóstico.
- **Commits por assunto**, com mensagens que dizem o que mudou.

## O que deu errado e como resolvi

- **A imagem da aplicação do curso não existia mais** (o registro público devolvia 404). Escrevi uma aplicação Flask própria, compatível com as mesmas variáveis de ambiente (`AWS_BUCKET`, `AWS_DYNAMODB_TABLE`, `AWS_REGION`, `US_STATE`), e publiquei a imagem no meu ECR.
- **O CloudShell tem só 1 GB de home**, pouco para os providers do Terraform. Passei o diretório de trabalho do Terraform para `/tmp` (`TF_DATA_DIR`) e refazia o `terraform init` a cada sessão.
- **O Mód. 4 precisava de rede privada entre a máquina do Ansible e os servidores.** Migrei a execução do CloudShell para uma EC2 de trabalho na mesma VPC; o roteiro rodou sem adaptações e o security group dos servidores passou a aceitar o tráfego dessa máquina.

## O que eu aprendi

- Um módulo do Terraform com `for_each` transforma "mais um cliente" em configuração, não em trabalho manual.
- State remoto com lock é o que permite que mais de uma pessoa (ou mais de um pipeline) mexa na mesma infraestrutura sem corromper o state.
- Deixar o Terraform escrever o inventário do Ansible fecha o ciclo: quem cria o servidor já avisa quem vai configurá-lo, e o destroy remove a linha.
- Monitoramento sintético mede o que o usuário sente; um alarme só vale quando chega a quem pode agir, por isso o Slack.

## Stack

AWS (EC2, IAM, S3, DynamoDB, ECR, ECS Fargate, EKS, ALB, Route 53, ACM, CodePipeline, CodeBuild, Lambda, DynamoDB Streams, CloudWatch Synthetics e Alarms, SNS, Amazon Q Developer in chat applications) · Terraform · Ansible · Git/GitHub · Docker · Kubernetes · Helm · AWS Load Balancer Controller · Python/Flask · Nginx · Gunicorn · Slack

## Repositório de código do curso

O código do Terraform e do Ansible, como foi usado nos módulos 3 e 4, também está em [`xykodevops/human-gov-infrastructure`](https://github.com/xykodevops/human-gov-infrastructure). Este repositório reúne o estudo de caso, os registros sanitizados e as evidências.

---

Construído na prática durante o Bootcamp DevOps Cloud 2.0 (The Cloud Bootcamp).

**Portfólio completo:** [Cloud, DevOps e Agentes de IA](https://medium.com/@xyko/portf%C3%B3lio-cloud-devops-e-agentes-de-ia-5ae8948780c5) — todos os projetos, com artigos e repositórios.

**Francisco Corrêa (Xyko)** · [LinkedIn](https://www.linkedin.com/in/francisco-corr%C3%AAa) · [Medium](https://medium.com/@xyko) · [GitHub](https://github.com/xykodevops)
