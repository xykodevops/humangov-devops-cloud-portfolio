# Módulo 7 · CI/CD com CodePipeline, CodeBuild e EKS

Publicar uma versão da HumanGov deixa de ser um `kubectl apply` manual. Cada push no GitHub gera uma imagem, passa por testes, vai para o staging e só chega à produção depois de uma aprovação.

## Arquitetura

```mermaid
flowchart LR
  GH[push no GitHub] --> B[Build: imagem no ECR]
  B --> T[Test: pytest dentro da imagem]
  T --> S[Deploy no staging]
  S --> M{Aprovação manual}
  M --> P[Deploy na produção: california e florida]
  T -.falhou.-> X[o pipeline para]
```

- **Uma imagem por commit.** A tag é o hash do commit, e a mesma imagem testada vai para o staging e para a produção.
- **Os testes rodam dentro da imagem** que será publicada, não em um ambiente parecido.
- **Um buildspec para os dois deploys.** A variável `STATES` diz onde publicar: `staging` ou `california florida`.

## O que fiz

1. Criei o ambiente de staging: mais um item na lista do Terraform, um manifesto e uma regra no Ingress.
2. Conectei o GitHub à AWS, com acesso só ao repositório da aplicação.
3. Escrevi os testes e os buildspecs e troquei a imagem fixa dos manifestos por um marcador (`CONTAINER_IMAGE`), que o deploy substitui.
4. Criei os projetos do CodeBuild, as roles e o pipeline a partir de um JSON.
5. Mudei o título da página e acompanhei: staging com a versão nova, produção com a antiga e, depois da aprovação, as duas iguais.
6. Simulei três erros de desenvolvedor. O teste barrou o pipeline (7 falhas) e o staging não mudou.
7. Corrigi com `git revert`, e a correção seguiu até a produção.

## Decisões

- **Pipeline em arquivo**, não montado por cliques: dá para revisar e recriar.
- **Permissões mínimas.** O build grava só no repositório da aplicação no ECR. Os deploys editam só o namespace `default` do cluster, por access entry, em vez de administrar o cluster inteiro.
- **CodeBuild fora da VPC do cluster.** O endpoint do EKS é acessível, e assim não sobram interfaces de rede presas à VPC na hora de destruir.
- **Espera pelo rollout.** O deploy só termina quando os pods novos ficam prontos; se não ficarem, a etapa falha.
- **Imagem base pelo ECR Public**, para o build não depender do limite de downloads do Docker Hub.

## O que eu mudaria em produção

- Testes da aplicação real, e não só do módulo de exemplo, e um teste de fumaça no staging antes da aprovação.
- Varredura de vulnerabilidades na imagem.
- Aviso da aprovação pendente no Slack.
- Cluster separado para o staging.
- Pipeline, projetos e roles no Terraform.

## Arquivos

- [`cicd/`](cicd/): buildspecs de build, teste e deploy.
- [`pipeline/pipeline.json`](pipeline/pipeline.json): a definição do pipeline.
- [`tests/`](tests/): o módulo de exemplo e os testes.
- [`k8s/humangov-staging.yaml`](k8s/humangov-staging.yaml): o manifesto do staging, com o marcador da imagem.

A aplicação usada é a do curso e não está neste repositório. Conta, sufixo do bucket, conexão e domínio foram trocados por marcadores.

## Evidências

![Pipeline](../imagens/07-01-pipeline-6-etapas.png)

*As 6 etapas concluídas.*

![Aguardando aprovação](../imagens/07-02-aguardando-aprovacao.png)

*O pipeline parado na aprovação manual, com a produção ainda na versão antiga.*

![Staging](../imagens/07-03-staging-antes-da-producao.png)

*O staging com o título novo, antes da produção.*

![Teste barra o pipeline](../imagens/07-04-teste-barra-o-pipeline.png)

*O erro proposital para o pipeline na etapa de teste.*

![Log dos testes](../imagens/07-05-log-dos-testes.png)

*Os testes antes e depois do erro; a imagem do staging não muda.*

![Revert](../imagens/07-06-revert-em-producao.png)

*A correção com `git revert` chega à produção.*
