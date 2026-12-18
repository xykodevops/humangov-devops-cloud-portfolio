# Módulo 3 · Infraestrutura como código com Terraform

Um módulo do Terraform que cria o ambiente isolado de um estado, chamado uma vez para cada estado da lista.

## O que o módulo cria (por estado)

- **Security group** com as portas 22 e 80.
- **EC2** `t2.micro` (Ubuntu), com o key pair do projeto.
- **Tabela DynamoDB** `humangov-<estado>-dynamodb`, com cobrança por requisição.
- **Bucket S3** `humangov-<estado>-s3-<sufixo>`, com um sufixo aleatório (`random_string`) para o nome ser único.

Com `for_each = toset(var.states)` e a lista `["california", "florida", "texas"]`, o mesmo módulo gerou **15 recursos** (5 por estado).

## State remoto

O state fica num bucket S3 com criptografia, e o lock numa tabela DynamoDB (`humangov-terraform-state-lock-table`). Assim, duas execuções ao mesmo tempo não corrompem o state, e ele não depende da máquina de quem rodou.

```hcl
terraform {
  backend "s3" {
    bucket         = "<terraform-state-bucket>"
    key            = "terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "humangov-terraform-state-lock-table"
  }
}
```

## Arquivos

- [`terraform/main.tf`](terraform/main.tf): provider e chamada do módulo com `for_each`.
- [`terraform/variables.tf`](terraform/variables.tf): a lista de estados.
- [`terraform/outputs.tf`](terraform/outputs.tf): DNS público, tabela e bucket de cada estado.
- [`terraform/modules/aws_humangov_infrastructure/`](terraform/modules/aws_humangov_infrastructure/): o módulo.

O bucket do state foi substituído por `<terraform-state-bucket>`.

## Evidências

![EC2 por estado](../imagens/03-01-ec2-por-estado.png)

*Três instâncias, uma por estado, criadas pelo mesmo módulo.*

![Buckets S3](../imagens/03-02-buckets-s3.png)

*Um bucket por estado, com sufixo aleatório.*

![DynamoDB](../imagens/03-03-dynamodb-e-lock.png)

*Uma tabela por estado e a tabela de lock do backend.*

![Repositório](../imagens/03-04-repo-infra.png)

![Arquivos do Terraform](../imagens/03-05-arquivos-terraform.png)

*O código no repositório de infraestrutura (commit `c2c34bf`).*

![Destroy](../imagens/03-06-destroy.png)

*`terraform destroy`: 15 recursos destruídos.*
