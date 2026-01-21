# LocalStack Community Edition Services

This document lists all AWS services available in the **free LocalStack Community Edition** (no license or account required).

## Available Services in Community Edition

### Core Compute & Storage
- **S3** - Simple Storage Service
- **Lambda** - Serverless functions (with limited persistence)
- **EC2** - Elastic Compute Cloud (with limited support)

### Databases
- **DynamoDB** - NoSQL database
- **OpenSearch** - Search and analytics engine

### Networking
- **Route53** - DNS service
- **API Gateway V1** - REST API only (V2 requires Pro)

### Messaging & Events
- **SQS** - Simple Queue Service
- **SNS** - Simple Notification Service
- **Kinesis Data Streams** - Real-time data streaming
- **EventBridge/CloudWatch Events** - Event-driven architecture (with limited support)

### Developer Tools & Infrastructure
- **CloudFormation** - Infrastructure as Code (with limited support)
- **CloudWatch** - Monitoring and logging (including CloudWatch Logs)
- **IAM** - Identity and Access Management
- **STS** - Security Token Service
- **Secrets Manager** - Secret storage and rotation
- **Systems Manager (SSM)** - Parameter Store and systems management
- **KMS** - Key Management Service
- **ACM** - AWS Certificate Manager

### Application Integration
- **Step Functions** - Workflow orchestration (no persistence)

### Analytics
- **Redshift** - Data warehouse (basic mocking only; advanced features require Ultimate)

### Email & Notifications
- **SES** - Simple Email Service (V1 APIs only; SMTP requires Ultimate)

## Important Notes

### Limitations in Community Edition

1. **Persistence**: Many services have limited or no persistence in the Community Edition. Data may not survive LocalStack restarts without additional configuration.

2. **API Gateway**: Only REST APIs (V1) are available. HTTP APIs, WebSocket APIs, and Management APIs require Pro (Base plan or higher).

3. **Lambda**: Basic Lambda execution is supported, but advanced features like Lambda Layers and managed instances require a Pro license.

4. **EC2**: Limited support compared to Pro plans. Basic instance operations are available.

5. **CloudFormation**: Core functionality works, but some advanced features or resource types may require Pro.

6. **Redshift**: Only basic mocking is available. The Redshift Data API and advanced features require Ultimate plan.

7. **SES**: V1 APIs are available for basic email sending, but SMTP support requires Ultimate plan.

## What Requires Pro Plans

### Base Plan Required
- ECS (Elastic Container Service)
- ECR (Elastic Container Registry)
- RDS (Relational Database Service)
- ElastiCache
- CloudFront
- ELB/ALB/NLB (Load Balancers)
- API Gateway V2 (HTTP, WebSocket)
- Cognito (Identity & User Pools)
- AppConfig

### Ultimate Plan Required
- EKS (Elastic Kubernetes Service)
- X-Ray (Distributed tracing)
- Athena (SQL queries on S3)
- Glue (ETL and Data Catalog)
- EMR (Big Data processing)
- MSK (Managed Kafka)
- AppSync (GraphQL)
- SageMaker (Machine Learning)
- Neptune (Graph database)
- Kinesis Data Firehose
- AWS Batch
- Amplify
- Transfer Family
- Organizations
- Backup

## Getting Started with Community Edition

To use LocalStack Community Edition:

```bash
# Start LocalStack (uses Community Edition by default)
localstack start

# Or explicitly disable Pro features
ACTIVATE_PRO=0 localstack start

# Set environment variables for AWS CLI
export AWS_ENDPOINT_URL=http://localhost:4566
export AWS_DEFAULT_REGION=us-east-1

# Use AWS CLI with LocalStack
aws --endpoint-url=$AWS_ENDPOINT_URL s3 mb s3://my-bucket
aws --endpoint-url=$AWS_ENDPOINT_URL dynamodb list-tables
```

## Summary

The LocalStack Community Edition provides a robust set of core AWS services for local development and testing, including:

- **Storage**: S3 for object storage
- **Compute**: Lambda for serverless, EC2 for virtual machines
- **Database**: DynamoDB for NoSQL
- **Messaging**: SQS, SNS, Kinesis for event-driven architectures
- **Infrastructure**: CloudFormation, IAM, CloudWatch for automation and security
- **Integration**: API Gateway (REST), Step Functions for workflows

This is sufficient for most local development scenarios involving common AWS services. Pro plans add container orchestration (ECS/EKS), managed databases (RDS), advanced analytics (Athena, Glue), and specialized services (X-Ray, AppSync, SageMaker).

## Resources

- [LocalStack Documentation](https://docs.localstack.cloud/)
- [LocalStack Service Coverage](https://docs.localstack.cloud/references/coverage/)
- [LocalStack GitHub Repository](https://github.com/localstack/localstack)
- [LocalStack Community Support](https://discuss.localstack.cloud/)
