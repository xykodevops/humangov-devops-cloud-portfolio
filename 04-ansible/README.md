# Módulo 4 · Gerenciamento de configuração com Ansible

O Terraform cria os servidores; o Ansible instala e publica a aplicação neles. A ligação entre os dois é o inventário, que o próprio Terraform escreve.

## O que mudou no Terraform

- **IAM role por estado** com as policies gerenciadas de S3 e DynamoDB, e um **instance profile** na EC2: a aplicação acessa a tabela e o bucket sem chave de acesso no servidor.
- **Security group** com as portas 22, 80 e 5000, e entrada liberada a partir do security group da máquina que roda o Terraform e o Ansible (`<ide-security-group-id>`).
- **Provisioners `local-exec`** na EC2:
  - na criação, rodam `ssh-keyscan` e acrescentam uma linha ao `/etc/ansible/hosts` com o IP privado e as variáveis do estado (`us_state`, `aws_region`, `aws_s3_bucket`, `aws_dynamodb_table`);
  - no destroy, removem essa linha com `sed`.

Resultado: 9 recursos por estado. Com California, Florida e Nevada, **27 recursos**.

## A role `humangov_webapp`

1. Atualiza o sistema e instala Nginx, Python e dependências.
2. Libera o Nginx no UFW.
3. Cria o diretório do projeto e um virtualenv.
4. Copia e descompacta a aplicação, e instala os `requirements.txt`.
5. Cria o serviço `humangov` no systemd: Gunicorn servindo a aplicação por um socket Unix, com as variáveis do estado vindas do inventário.
6. Configura o Nginx como proxy reverso para esse socket.

Os handlers só reiniciam o Nginx e o Gunicorn quando algo muda.

```bash
ansible all -m ping
ansible-playbook deploy-humangov.yml
```

## Como foi executado

O roteiro rodou numa EC2 de trabalho na mesma VPC dos servidores, porque o Ansible conecta pelo IP privado. Primeiro com um estado, depois com California, Florida e Nevada (18 recursos novos), rodando o playbook de novo. No fim, commit e push dos dois repositórios e `terraform destroy`.

## Arquivos

- [`terraform/`](terraform/): a versão final do módulo (IAM, provisioners, variável `region`).
- [`ansible/`](ansible/): `ansible.cfg`, o playbook `deploy-humangov.yml` e a role `humangov_webapp` (defaults, handlers, tasks e templates do systemd e do Nginx).

A aplicação usada neste módulo é a do curso e não está neste repositório.

## Evidências

![Commits da infraestrutura](../imagens/04-01-commits-infra.png)

![Commits da aplicação](../imagens/04-02-commits-app.png)

*Os commits dos dois repositórios.*

![EC2 em três estados](../imagens/04-03-ec2-tres-estados.png)

*Os servidores de California, Florida e Nevada em execução.*

![App em Nevada](../imagens/04-04-app-nevada.png)

*A aplicação publicada pelo Ansible no estado de Nevada, com um funcionário cadastrado.*

![Isolamento e push](../imagens/04-05-isolamento-e-push.png)

*Itens por tabela DynamoDB (um ambiente por estado), commit e push.*

![Destroy](../imagens/04-06-destroy.png)

*`terraform destroy`: 27 recursos destruídos e o inventário do Ansible vazio.*
