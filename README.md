# LocalStack Demo Project

A simple demonstration of deploying a serverless stack (Lambda + DynamoDB + S3) to LocalStack using the CLI and AWS CLI tools.

## Overview

This project demonstrates how to use LocalStack's free Community Edition to develop and test AWS services locally without requiring a paid license or LocalStack account. The demo includes:

- **AWS Lambda**: A Python function that processes events
- **Amazon DynamoDB**: A table for storing structured data
- **Amazon S3**: A bucket for storing files

## Prerequisites

- LocalStack CLI installed
- AWS CLI installed
- Docker running
- Python 3.11+ (for Lambda runtime)

## Getting Started

### 1. Start LocalStack

Start LocalStack using the Community Edition (no authentication required):

```bash
localstack start
```

Or explicitly disable Pro features:

```bash
ACTIVATE_PRO=0 localstack start
```

Verify LocalStack is running:

```bash
localstack status
```

### 2. Set Environment Variables

Configure your shell to use LocalStack's endpoint:

```bash
export AWS_ENDPOINT_URL=http://localhost:4566
export AWS_DEFAULT_REGION=us-east-1
```

### 3. Create the Lambda Function

Create a simple Lambda function that writes to both DynamoDB and S3:

```bash
cat > lambda_function.py << 'EOF'
import json
import boto3
import os

# LocalStack automatically configures boto3 endpoints inside Lambda
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')

def handler(event, context):
    table_name = os.environ.get('TABLE_NAME', 'demo-table')
    bucket_name = os.environ.get('BUCKET_NAME', 'demo-bucket')

    # Write to DynamoDB
    table = dynamodb.Table(table_name)
    table.put_item(Item={
        'id': '123',
        'message': 'Hello from Lambda!',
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
EOF
```

Package the Lambda function:

```bash
zip lambda.zip lambda_function.py
```

### 4. Deploy the Infrastructure

#### Create S3 Bucket

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL s3 mb s3://demo-bucket
```

#### Create DynamoDB Table

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL dynamodb create-table \
    --table-name demo-table \
    --attribute-definitions AttributeName=id,AttributeType=S \
    --key-schema AttributeName=id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST
```

#### Create IAM Role

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL iam create-role \
    --role-name lambda-demo-role \
    --assume-role-policy-document '{
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "lambda.amazonaws.com"},
            "Action": "sts:AssumeRole"
        }]
    }'
```

#### Deploy Lambda Function

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL lambda create-function \
    --function-name demo-lambda \
    --runtime python3.11 \
    --role arn:aws:iam::000000000000:role/lambda-demo-role \
    --handler lambda_function.handler \
    --zip-file fileb://lambda.zip \
    --environment Variables="{TABLE_NAME=demo-table,BUCKET_NAME=demo-bucket}"
```

### 5. Test the Stack

#### Invoke the Lambda Function

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL lambda invoke \
    --function-name demo-lambda \
    --cli-binary-format raw-in-base64-out \
    --payload '{"test": "data"}' \
    response.json
```

**Note:** The `--cli-binary-format raw-in-base64-out` flag is required for AWS CLI v2 to properly handle JSON payloads

#### View the Response

```bash
cat response.json
```

#### Check DynamoDB

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL dynamodb scan \
    --table-name demo-table
```

#### Check S3

List objects in the bucket:

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL s3 ls s3://demo-bucket/
```

View the Lambda output file:

```bash
aws --endpoint-url=$AWS_ENDPOINT_URL s3 cp s3://demo-bucket/lambda-output.json -
```

## Useful LocalStack CLI Commands

```bash
# Check LocalStack status
localstack status

# View logs
localstack logs

# List running services
localstack status services

# Wait for LocalStack to be ready
localstack wait

# Stop LocalStack
localstack stop
```

## Clean Up Resources

When you're done testing, clean up the resources:

```bash
# Delete Lambda function
aws --endpoint-url=$AWS_ENDPOINT_URL lambda delete-function \
    --function-name demo-lambda

# Delete DynamoDB table
aws --endpoint-url=$AWS_ENDPOINT_URL dynamodb delete-table \
    --table-name demo-table

# Delete S3 bucket and contents
aws --endpoint-url=$AWS_ENDPOINT_URL s3 rb s3://demo-bucket --force

# Delete IAM role
aws --endpoint-url=$AWS_ENDPOINT_URL iam delete-role \
    --role-name lambda-demo-role
```

## Using LocalStack Community Edition

LocalStack Community Edition is completely free and provides:

- Core AWS service emulation (S3, DynamoDB, Lambda, SQS, SNS, etc.)
- Local development and testing
- No account or license required
- No authentication needed

Pro features (advanced services, persistence, cloud pods, etc.) require a paid license, but the Community Edition is fully functional for most local development needs.

## Docker Compose Configuration (Optional)

If you prefer using Docker Compose, create a `docker-compose.yml`:

```yaml
version: '3.8'

services:
  localstack:
    image: localstack/localstack
    ports:
      - "4566:4566"
    environment:
      - ACTIVATE_PRO=0
      - SERVICES=lambda,dynamodb,s3,iam
    volumes:
      - ./localstack-data:/var/lib/localstack
```

Start with:

```bash
docker-compose up -d
```

## Troubleshooting

- **LocalStack not starting**: Ensure Docker is running
- **Connection refused**: Verify LocalStack is listening on port 4566
- **Lambda function fails**: Check LocalStack logs with `localstack logs`
- **AWS CLI errors**: Ensure you're using `--endpoint-url=http://localhost:4566`

## Resources

- [LocalStack Documentation](https://docs.localstack.cloud/)
- [LocalStack Community Edition](https://docs.localstack.cloud/getting-started/installation/)
- [AWS CLI Command Reference](https://docs.aws.amazon.com/cli/latest/)
