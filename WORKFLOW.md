# LocalStack to AWS Production Workflow

This guide explains how to seamlessly develop with LocalStack locally and deploy to production AWS accounts.

## The Core Principle: Environment-Based Configuration

The key is to **never hardcode endpoints or credentials**. Your application code should be environment-agnostic and use configuration that changes based on where it's running.

## How the "Switch" Works

### 1. Lambda Functions (Serverless)

Lambda functions are actually the **easiest** case because:

**In LocalStack:**
- boto3 automatically points to LocalStack services
- No endpoint URLs needed

**In Production AWS:**
- boto3 automatically points to real AWS services
- No endpoint URLs needed
- **Same code works in both environments!**

```python
# This code works in BOTH LocalStack and AWS Lambda
import boto3

dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')
```

The AWS Lambda runtime automatically configures boto3 with proper credentials and endpoints. LocalStack does the same thing in its simulated environment.

### 2. Local Development / Testing Scripts

For code running on your laptop (not in Lambda), you need environment-aware configuration:

```python
import os
import boto3

# Check if we're in local development
endpoint_url = os.getenv('AWS_ENDPOINT_URL')  # Set to http://localhost:4566 for LocalStack

# Create clients with conditional endpoint
dynamodb = boto3.resource(
    'dynamodb',
    endpoint_url=endpoint_url  # None in production, localhost:4566 in local
)

s3 = boto3.client(
    's3',
    endpoint_url=endpoint_url
)
```

**Environment variables control the switch:**

```bash
# Local development
export AWS_ENDPOINT_URL=http://localhost:4566
export AWS_DEFAULT_REGION=us-east-1
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test

# Production (unset or don't set these)
unset AWS_ENDPOINT_URL
# Use real AWS credentials via IAM roles or AWS CLI configuration
```

## Typical Developer Workflow

### Phase 1: Local Development

```bash
# Start LocalStack
localstack start

# Set environment for local development
export AWS_ENDPOINT_URL=http://localhost:4566
export AWS_DEFAULT_REGION=us-east-1

# Create infrastructure locally
aws --endpoint-url=$AWS_ENDPOINT_URL s3 mb s3://my-bucket
aws --endpoint-url=$AWS_ENDPOINT_URL dynamodb create-table ...

# Run your application locally
python app.py  # Uses LocalStack via AWS_ENDPOINT_URL
```

### Phase 2: Deployment to AWS

Most teams use **Infrastructure as Code (IaC)** tools:

#### Option A: AWS SAM (Serverless Application Model)

```yaml
# template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31

Resources:
  DemoFunction:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: src/
      Handler: lambda_function.handler
      Runtime: python3.11
      Environment:
        Variables:
          TABLE_NAME: !Ref DemoTable
          BUCKET_NAME: !Ref DemoBucket
      Policies:
        - DynamoDBCrudPolicy:
            TableName: !Ref DemoTable
        - S3CrudPolicy:
            BucketName: !Ref DemoBucket

  DemoTable:
    Type: AWS::DynamoDB::Table
    Properties:
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - AttributeName: id
          AttributeType: S
      KeySchema:
        - AttributeName: id
          KeyType: HASH

  DemoBucket:
    Type: AWS::S3::Bucket
```

**Workflow:**
```bash
# Test locally with LocalStack
samlocal deploy --guided  # SAM wrapper for LocalStack

# Deploy to AWS production
sam deploy --guided  # Real AWS
```

#### Option B: Terraform

```hcl
# main.tf
provider "aws" {
  region = var.aws_region

  # LocalStack override (only in local)
  endpoints {
    s3       = var.localstack_endpoint
    dynamodb = var.localstack_endpoint
    lambda   = var.localstack_endpoint
  }

  skip_credentials_validation = var.use_localstack
  skip_metadata_api_check    = var.use_localstack
  skip_requesting_account_id = var.use_localstack
}

resource "aws_dynamodb_table" "demo" {
  name         = "demo-table"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }
}

resource "aws_s3_bucket" "demo" {
  bucket = "demo-bucket"
}

resource "aws_lambda_function" "demo" {
  function_name = "demo-lambda"
  handler       = "lambda_function.handler"
  runtime       = "python3.11"
  filename      = "lambda.zip"
  role          = aws_iam_role.lambda_role.arn

  environment {
    variables = {
      TABLE_NAME  = aws_dynamodb_table.demo.name
      BUCKET_NAME = aws_s3_bucket.demo.id
    }
  }
}
```

**Workflow:**
```bash
# Local development
export TF_VAR_use_localstack=true
export TF_VAR_localstack_endpoint=http://localhost:4566
terraform apply

# Production
unset TF_VAR_use_localstack
unset TF_VAR_localstack_endpoint
terraform apply  # Uses real AWS
```

#### Option C: AWS CDK

```python
# app.py
from aws_cdk import (
    Stack,
    aws_lambda as lambda_,
    aws_dynamodb as dynamodb,
    aws_s3 as s3,
)

class DemoStack(Stack):
    def __init__(self, scope, id, **kwargs):
        super().__init__(scope, id, **kwargs)

        # These definitions work for both LocalStack and AWS
        table = dynamodb.Table(
            self, "DemoTable",
            partition_key=dynamodb.Attribute(
                name="id",
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST
        )

        bucket = s3.Bucket(self, "DemoBucket")

        fn = lambda_.Function(
            self, "DemoFunction",
            runtime=lambda_.Runtime.PYTHON_3_11,
            handler="lambda_function.handler",
            code=lambda_.Code.from_asset("src"),
            environment={
                "TABLE_NAME": table.table_name,
                "BUCKET_NAME": bucket.bucket_name
            }
        )

        table.grant_read_write_data(fn)
        bucket.grant_read_write(fn)
```

**Workflow:**
```bash
# Local development with LocalStack
cdklocal deploy

# Production
cdk deploy  # Real AWS
```

## Best Practices for Seamless Switching

### 1. Use Environment Variables for Configuration

```python
# config.py
import os

class Config:
    AWS_ENDPOINT_URL = os.getenv('AWS_ENDPOINT_URL')  # None in production
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    TABLE_NAME = os.getenv('TABLE_NAME', 'demo-table')
    BUCKET_NAME = os.getenv('BUCKET_NAME', 'demo-bucket')

# app.py
from config import Config
import boto3

dynamodb = boto3.resource('dynamodb', endpoint_url=Config.AWS_ENDPOINT_URL)
```

### 2. Use Infrastructure as Code (IaC)

Don't manually create resources with `aws` CLI commands. Use:
- **CloudFormation/SAM** (AWS native)
- **Terraform** (multi-cloud)
- **CDK** (code-based IaC)
- **Pulumi** (code-based IaC)

### 3. Resource Naming Strategy

```python
# Use environment prefixes
ENVIRONMENT = os.getenv('ENVIRONMENT', 'local')  # local, dev, staging, prod
TABLE_NAME = f"{ENVIRONMENT}-demo-table"
BUCKET_NAME = f"{ENVIRONMENT}-demo-bucket"
```

### 4. Separate Configuration Files

```
project/
├── config/
│   ├── local.env       # LocalStack settings
│   ├── dev.env         # AWS dev account
│   ├── staging.env     # AWS staging
│   └── prod.env        # AWS production
├── src/
│   └── lambda_function.py
└── infrastructure/
    └── template.yaml
```

### 5. CI/CD Pipeline

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      # Start LocalStack for testing
      - name: Start LocalStack
        run: |
          docker run -d -p 4566:4566 localstack/localstack

      # Run integration tests against LocalStack
      - name: Run Tests
        env:
          AWS_ENDPOINT_URL: http://localhost:4566
        run: pytest tests/

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      # Deploy to real AWS (no endpoint URL)
      - name: Deploy to AWS
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        run: sam deploy --no-confirm-changeset
```

## Common Patterns

### Pattern 1: Wrapper Function

```python
# aws_helpers.py
import os
import boto3

def get_dynamodb_resource():
    """Get DynamoDB resource configured for current environment"""
    endpoint = os.getenv('AWS_ENDPOINT_URL')
    return boto3.resource('dynamodb', endpoint_url=endpoint)

def get_s3_client():
    """Get S3 client configured for current environment"""
    endpoint = os.getenv('AWS_ENDPOINT_URL')
    return boto3.client('s3', endpoint_url=endpoint)

# Usage in your code
from aws_helpers import get_dynamodb_resource, get_s3_client

dynamodb = get_dynamodb_resource()
s3 = get_s3_client()
```

### Pattern 2: Boto3 Session Configuration

```python
import os
import boto3

def create_aws_session():
    """Create boto3 session for current environment"""
    endpoint = os.getenv('AWS_ENDPOINT_URL')

    session = boto3.Session(
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_REGION', 'us-east-1')
    )

    # Return clients with optional endpoint override
    return {
        'dynamodb': session.resource('dynamodb', endpoint_url=endpoint),
        's3': session.client('s3', endpoint_url=endpoint),
    }

aws = create_aws_session()
dynamodb = aws['dynamodb']
s3 = aws['s3']
```

## Environment-Specific Configuration Files

### Local Development (.env.local)

```bash
AWS_ENDPOINT_URL=http://localhost:4566
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
ENVIRONMENT=local
TABLE_NAME=local-demo-table
BUCKET_NAME=local-demo-bucket
```

### Development AWS (.env.dev)

```bash
# AWS_ENDPOINT_URL is not set (uses real AWS)
AWS_REGION=us-east-1
ENVIRONMENT=dev
TABLE_NAME=dev-demo-table
BUCKET_NAME=dev-demo-bucket
# AWS credentials handled by IAM roles or AWS CLI profile
```

### Production AWS (.env.prod)

```bash
# AWS_ENDPOINT_URL is not set (uses real AWS)
AWS_REGION=us-east-1
ENVIRONMENT=prod
TABLE_NAME=prod-demo-table
BUCKET_NAME=prod-demo-bucket
# AWS credentials handled by IAM roles or AWS CLI profile
```

## Testing Strategy

### Unit Tests

```python
# test_lambda.py
import pytest
from unittest.mock import Mock, patch
from lambda_function import handler

def test_handler():
    # Mock boto3 clients
    with patch('lambda_function.dynamodb') as mock_dynamodb, \
         patch('lambda_function.s3') as mock_s3:

        mock_table = Mock()
        mock_dynamodb.Table.return_value = mock_table

        event = {"test": "data"}
        context = Mock()

        response = handler(event, context)

        assert response['statusCode'] == 200
        mock_table.put_item.assert_called_once()
        mock_s3.put_object.assert_called_once()
```

### Integration Tests (Against LocalStack)

```python
# test_integration.py
import os
import boto3
import pytest

@pytest.fixture(scope="session")
def aws_clients():
    """Create AWS clients pointing to LocalStack"""
    endpoint = os.getenv('AWS_ENDPOINT_URL', 'http://localhost:4566')

    return {
        'dynamodb': boto3.resource('dynamodb', endpoint_url=endpoint),
        's3': boto3.client('s3', endpoint_url=endpoint),
        'lambda': boto3.client('lambda', endpoint_url=endpoint),
    }

def test_lambda_integration(aws_clients):
    """Test Lambda function end-to-end against LocalStack"""
    lambda_client = aws_clients['lambda']

    response = lambda_client.invoke(
        FunctionName='demo-lambda',
        Payload='{"test": "data"}'
    )

    assert response['StatusCode'] == 200

    # Verify data in DynamoDB
    table = aws_clients['dynamodb'].Table('demo-table')
    item = table.get_item(Key={'id': '123'})
    assert 'Item' in item

    # Verify data in S3
    s3_obj = aws_clients['s3'].get_object(
        Bucket='demo-bucket',
        Key='lambda-output.json'
    )
    assert s3_obj['Body'].read()
```

## Deployment Strategies

### Strategy 1: Manual Deployment

```bash
# Deploy infrastructure
cd infrastructure/
terraform apply -var-file=environments/prod.tfvars

# Deploy application code
cd ../
aws lambda update-function-code \
    --function-name prod-demo-lambda \
    --zip-file fileb://lambda.zip
```

### Strategy 2: CI/CD Pipeline

```yaml
# GitLab CI example
stages:
  - test
  - deploy

test:
  stage: test
  services:
    - docker:dind
  before_script:
    - docker run -d -p 4566:4566 localstack/localstack
    - sleep 10
  script:
    - export AWS_ENDPOINT_URL=http://localhost:4566
    - pytest tests/

deploy-dev:
  stage: deploy
  only:
    - develop
  script:
    - cd infrastructure/
    - terraform init
    - terraform apply -var-file=environments/dev.tfvars -auto-approve

deploy-prod:
  stage: deploy
  only:
    - main
  when: manual
  script:
    - cd infrastructure/
    - terraform init
    - terraform apply -var-file=environments/prod.tfvars -auto-approve
```

### Strategy 3: Multi-Account AWS Organizations

```bash
# Different AWS accounts for different environments

# Development account (123456789012)
aws configure --profile dev
aws lambda deploy --profile dev

# Production account (987654321098)
aws configure --profile prod
aws lambda deploy --profile prod
```

## Troubleshooting

### Issue: Code works in LocalStack but fails in AWS

**Common causes:**
- IAM permissions not set correctly in AWS
- Resource names don't match between environments
- Timeouts or memory limits too low in AWS Lambda
- VPC configuration blocking access to AWS services

**Solution:**
```python
# Add error logging to identify the issue
import logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def handler(event, context):
    try:
        logger.info(f"Environment: {os.getenv('ENVIRONMENT')}")
        logger.info(f"Table: {os.getenv('TABLE_NAME')}")
        # ... your code
    except Exception as e:
        logger.error(f"Error: {str(e)}", exc_info=True)
        raise
```

### Issue: boto3 still connecting to LocalStack in AWS

**Cause:** `AWS_ENDPOINT_URL` environment variable set in Lambda

**Solution:**
- Check Lambda function environment variables in AWS Console
- Remove `AWS_ENDPOINT_URL` if present
- Redeploy the function

### Issue: Different behavior between LocalStack and AWS

**Cause:** LocalStack Community Edition has limitations

**Solutions:**
- Check [service coverage documentation](https://docs.localstack.cloud/references/coverage/)
- Consider LocalStack Pro for better AWS parity
- Test critical flows in actual AWS dev account before production

## Summary

The switch from LocalStack to AWS is **mostly seamless** when you:

1. ✅ Never hardcode endpoints or credentials
2. ✅ Use environment variables for configuration
3. ✅ Use IaC tools (SAM, Terraform, CDK) for infrastructure
4. ✅ Write code that works with or without endpoint URLs
5. ✅ Test in LocalStack, deploy to AWS with the same IaC definitions

**Lambda functions specifically** require zero code changes - they just work in both environments because the SDK is automatically configured.

## Additional Resources

- [LocalStack Documentation](https://docs.localstack.cloud/)
- [AWS SAM Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS CDK Documentation](https://docs.aws.amazon.com/cdk/)
- [boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
