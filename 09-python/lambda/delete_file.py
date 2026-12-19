"""Apaga do S3 o PDF de um funcionario excluido da tabela do estado (DynamoDB Streams)."""
import os

import boto3

s3 = boto3.client('s3')
BUCKET = os.environ['BUCKET']


def lambda_handler(event, context):
    for record in event['Records']:
        if record['eventName'] != 'REMOVE':
            continue
        pdf = record['dynamodb'].get('OldImage', {}).get('pdf', {}).get('S')
        if not pdf:
            print('Removed item has no PDF, nothing to delete.')
            continue
        s3.delete_object(Bucket=BUCKET, Key=pdf)
        print(f'Successfully deleted {pdf} from the S3 bucket.')
