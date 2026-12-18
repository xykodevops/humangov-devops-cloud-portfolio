# Módulo 5 · Containers com Docker, ECR e ECS Fargate

A HumanGov deixa os servidores EC2 do Mód. 4 e passa a rodar em containers gerenciados, sem máquina para configurar.

## Arquitetura

```mermaid
flowchart LR
  U[Usuário] -->|HTTP 80| ALB[Application Load Balancer]
  ALB --> N
  subgraph T["ECS Fargate: 2 tasks em zonas diferentes"]
    N[nginx :80] -->|localhost:8000| A[app Flask + Gunicorn]
  end
  A --> D[(DynamoDB)]
  A --> S[(S3)]
  ECR[ECR] -.imagens.-> T
```

- **Uma task, dois containers:** o Nginx recebe o tráfego do ALB e repassa para o Gunicorn por `localhost`, porque os dois dividem a mesma rede.
- **Duas tasks** (1 vCPU e 3 GB cada), distribuídas em duas zonas de disponibilidade.
- **Dados fora do container:** registros no DynamoDB e documentos no S3, criados pelo Terraform. O acesso é por IAM role da task, sem chave na imagem.

## O que fiz

1. Escrevi os Dockerfiles da aplicação e do proxy reverso e testei os dois juntos na EC2 de trabalho antes de publicar.
2. Publiquei as imagens em dois repositórios do ECR.
3. Enxuguei o módulo do Terraform: saíram EC2, security group e IAM role; ficaram DynamoDB e S3 (3 recursos por estado, contra 9 no Mód. 4).
4. Registrei a task definition por CLI, a partir de um JSON versionado, e criei o cluster e o service com o ALB pelo console.
5. Cadastrei um funcionário pela aplicação e conferi o item no DynamoDB e o PDF no S3.
6. Destruí tudo no fim: service, ALB, cluster, log group, security group e os recursos do Terraform. Ficaram só as imagens no ECR e a IAM role, que não tem custo.

O teste local imita a rede da task, com o Nginx dentro da rede do container da aplicação:

```bash
docker run -d --name app -p 8080:80 -e AWS_BUCKET=teste -e AWS_REGION=us-east-1 \
  -e AWS_DYNAMODB_TABLE=humangov-california-dynamodb -e US_STATE=california humangov-app
docker run -d --name nginx --network container:app humangov-nginx
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/
```

## Decisões

- **Cluster só com Fargate.** Um grupo de EC2 no cluster ficaria ocioso, já que as tasks rodam no Fargate.
- **Log group criado antes do deploy.** A policy `AmazonECSTaskExecutionRolePolicy` não permite criar log group; sem ele, a task pode falhar ao iniciar.
- **Security group próprio** para o serviço, em vez de abrir a porta 80 no `default` da VPC.
- **`.dockerignore`** para o pacote compactado da aplicação não ir para a imagem.

## O que eu mudaria em produção

- HTTPS no ALB e tasks sem IP público, aceitando tráfego só do ALB (aqui o mesmo security group atende os dois).
- Task role e execution role separadas, com acesso só à tabela e ao bucket do estado, no lugar das policies `FullAccess`.
- Imagem base com suporte ativo (o Python 3.8 já saiu de suporte) e tag por versão, não `latest`.
- Nginx como container essencial: se ele cair, a task deve ser substituída.
- Cluster, service e ALB também no Terraform.

## Arquivos

- [`app/`](app/): `Dockerfile` e `.dockerignore`.
- [`nginx/`](nginx/): `Dockerfile`, `nginx.conf` e `proxy_params`.
- [`ecs/taskdef-humangov.json`](ecs/taskdef-humangov.json): a task definition.
- [`terraform/`](terraform/): DynamoDB e S3 por estado.

A aplicação usada neste módulo é a do curso e não está neste repositório. Conta, sufixo do bucket e bucket de state foram trocados por `<account-id>`, `<suffix>` e `<terraform-state-bucket>`.

## Evidências

![Push no ECR](../imagens/05-01-push-ecr.png)

*As imagens da aplicação e do Nginx publicadas no ECR.*

![Serviço ECS](../imagens/05-02-servico-ecs.png)

*O serviço ativo no cluster, com 2 de 2 tasks em execução.*

![Tasks no Fargate](../imagens/05-03-tasks-fargate.png)

*As duas tasks rodando no Fargate.*

![Targets saudáveis](../imagens/05-04-targets-healthy.png)

*O target group do ALB com os dois destinos saudáveis, em zonas diferentes.*

![App pelo ALB](../imagens/05-05-app-no-alb.png)

*A aplicação acessada pelo endereço do ALB, com um funcionário de teste.*

![Clusters removidos](../imagens/05-06-clusters-removidos.png)

*Nenhum cluster ECS depois da limpeza.*

![Destroy](../imagens/05-07-destroy.png)

*`terraform destroy`: os 3 recursos destruídos.*
