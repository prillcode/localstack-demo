import json
import boto3
import os

dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')

def handler(event, context):
    table_name = os.environ.get('TABLE_NAME', 'demo-table')
    bucket_name = os.environ.get('BUCKET_NAME', 'demo-bucket')

    # Write to DynamoDB
    table = dynamodb.Table(table_name)
    table.put_item(Item={
        'id': '123',
        'message': 'Hello from Lambda on Localstack!',
        'data': json.dumps(event)
    })

    # Write to S3
    s3.put_object(
        Bucket=bucket_name,
        Key='lambda-output.json',
        Body=json.dumps({'status': 'success', 'event': event})
    )

    return {
        'statusCode': 200,
        'body': json.dumps('Successfully wrote to DynamoDB and S3!')
    }
