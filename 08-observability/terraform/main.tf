provider "aws" { region = "us-east-1" }

variable "states" { default = ["california", "florida"] }

resource "random_string" "suffix" {
  for_each = toset(var.states)
  length   = 4
  special  = false
  upper    = false
}

resource "aws_dynamodb_table" "state" {
  for_each     = toset(var.states)
  name         = "humangov-${each.key}-dynamodb"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"
  attribute {
    name = "id"
    type = "S"
  }
  tags = { Name = "humangov-${each.key}" }
}

resource "aws_s3_bucket" "state" {
  for_each = toset(var.states)
  bucket   = "humangov-${each.key}-s3-${random_string.suffix[each.key].result}"
  tags     = { Name = "humangov-${each.key}" }
}

output "state_infrastructure_outputs" {
  value = { for s in var.states : s => {
    dynamodb_table = aws_dynamodb_table.state[s].name
    s3_bucket      = aws_s3_bucket.state[s].bucket
  } }
}
