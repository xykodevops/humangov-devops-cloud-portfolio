# Módulo 6 · Kubernetes no EKS, com HTTPS e domínio próprio

A HumanGov passa do ECS Fargate (Mód. 5) para o Kubernetes. Cada estado ganha os seus pods e o seu endereço HTTPS, e todos dividem um único load balancer.

## Arquitetura

```mermaid
flowchart LR
  U[Usuário] -->|HTTPS 443| ALB[Application Load Balancer]
  R53[Route 53] -.alias por estado.-> ALB
  ACM[Certificado ACM] -.TLS.-> ALB
  subgraph EKS["EKS: nó em subnet privada"]
    NC[nginx california] --> AC[app california]
    NF[nginx florida] --> AF[app florida]
  end
  ALB -->|california.example.com| NC
  ALB -->|florida.example.com| NF
  AC --> DC[(DynamoDB e S3 california)]
  AF --> DF[(DynamoDB e S3 florida)]
```

- **Um Ingress, um ALB, um host por estado.** O AWS Load Balancer Controller lê o Ingress e cria o ALB com as regras. Host desconhecido recebe 404.
- **HTTPS em tudo:** o ALB usa um certificado curinga do ACM e redireciona HTTP para HTTPS (301).
- **Acesso à AWS sem chave:** o pod assume uma IAM role pela service account (IRSA), com o provedor OIDC do cluster.

## O que fiz

1. Criei com Terraform a tabela no DynamoDB e o bucket no S3 de cada estado.
2. Descrevi o cluster em [`cluster.yaml`](cluster.yaml), validei com `--dry-run` e criei com o eksctl.
3. Instalei o AWS Load Balancer Controller com Helm, com uma IAM role própria.
4. Publiquei a aplicação da California (app e Nginx), usando a imagem do Mód. 5 que já estava no ECR.
5. Criei o Ingress com HTTPS e apontei o domínio no Route 53 para o ALB.
6. Adicionei a Florida: um item na lista do Terraform, um manifesto e uma regra no Ingress, sem mexer na California.
7. Cadastrei um funcionário na California e conferi que nada apareceu na Florida.

Os comandos principais:

```bash
eksctl create cluster -f cluster.yaml

eksctl create iamserviceaccount --cluster=humangov-cluster --region=us-east-1 \
  --namespace=kube-system --name=aws-load-balancer-controller \
  --role-name AmazonEKSLoadBalancerControllerRole \
  --attach-policy-arn=arn:aws:iam::<account-id>:policy/AWSLoadBalancerControllerIAMPolicy --approve

helm upgrade --install aws-load-balancer-controller eks/aws-load-balancer-controller \
  --version 3.8.0 -n kube-system \
  --set clusterName=humangov-cluster --set region=us-east-1 --set vpcId=<vpc-id> \
  --set serviceAccount.create=false --set serviceAccount.name=aws-load-balancer-controller

eksctl create iamserviceaccount --cluster=humangov-cluster --region=us-east-1 \
  --namespace=default --name=humangov-pod-execution-role \
  --role-name HumanGovPodExecutionRole \
  --attach-policy-arn=arn:aws:iam::aws:policy/AmazonS3FullAccess \
  --attach-policy-arn=arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess --approve

kubectl apply -f k8s/
```

## Decisões

- **Nó em subnet privada.** O padrão do eksctl o colocaria em subnet pública, com IP externo, e deixaria o NAT Gateway pago sem uso.
- **Cluster em arquivo, não em flags.** A configuração fica versionada e recriar o cluster vira um comando.
- **Versão em suporte padrão:** Kubernetes 1.36, com o kubectl da mesma versão.
- **Policy do controller sem ampliar.** Comparei a que eu tinha com a da v3.8.0: só faltava uma permissão do Secrets Manager para segredos de Network Load Balancer, que este projeto não usa.
- **Requests, limits e readiness probe** em todos os containers, para o tráfego só chegar a pods prontos.
- **Limite de upload de 10 MB no Nginx.** O padrão de 1 MB recusaria um PDF maior.
- **Acesso só de leitura no console** para o meu usuário, por um access entry. A administração fica com a role da máquina de trabalho.

## O que eu mudaria em produção

- Uma role por estado, com acesso só à tabela e ao bucket dele, no lugar das policies `FullAccess`.
- Dois nós ou mais, em zonas diferentes, e pelo menos duas réplicas de cada deployment.
- Helm chart ou Kustomize no lugar de um manifesto copiado por estado.
- Um namespace por estado, com network policies.
- Login na aplicação e tag de imagem por versão, não `latest`.

## Arquivos

- [`cluster.yaml`](cluster.yaml): o cluster e o nodegroup.
- [`k8s/humangov-california.yaml`](k8s/humangov-california.yaml) e [`k8s/humangov-florida.yaml`](k8s/humangov-florida.yaml): app, Nginx, services e ConfigMap de cada estado.
- [`k8s/humangov-ingress-all.yaml`](k8s/humangov-ingress-all.yaml): o Ingress com os dois hosts.

O Terraform é o do [Mód. 5](../05-docker/terraform/), com `states = ["california", "florida"]`. A aplicação usada é a do curso e não está neste repositório. Conta, sufixos, IDs e domínio foram trocados por `<account-id>`, `<suffix>`, `<certificate-id>`, `<vpc-id>` e `example.com`.

O mesmo cluster serviu aos Mód. 7 e 9 e foi removido depois deles.

## Evidências

![Cluster e nó](../imagens/06-01-cluster-e-no.png)

*O cluster ativo, com o nó pronto e sem IP externo.*

![Load Balancer Controller](../imagens/06-02-lb-controller.png)

*O AWS Load Balancer Controller com 2 de 2 réplicas.*

![App da California](../imagens/06-03-california-https.png)

*A aplicação da California no domínio próprio.*

![App da Florida](../imagens/06-04-florida-https.png)

*A aplicação da Florida, no mesmo load balancer.*

![Pods, services e ingress](../imagens/06-05-pods-services-ingress.png)

*Os pods e services dos dois estados e o Ingress com os dois hosts.*

![Listeners do ALB](../imagens/06-06-alb-listeners.png)

*O ALB com HTTPS e o redirecionamento de HTTP.*

![Isolamento por estado](../imagens/06-07-isolamento-por-estado.png)

*O cadastro feito na California não aparece na Florida.*

![Teste de HTTPS](../imagens/06-08-https-e-redirect.png)

*O domínio responde 200 em HTTPS e 301 em HTTP.*
