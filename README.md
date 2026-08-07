# ReleaseWatch

ReleaseWatch is a serverless API for saving and checking application deployment results.

I built this project to get more practical experience with Python on AWS and to understand how an
application can be deployed, monitored, and managed with Terraform. A deployment can be recorded as
running, succeeded, or failed. The API also makes it possible to list recent deployments and check
only the failed ones.

## Architecture

```mermaid
flowchart LR
    Client --> API[API Gateway]
    API --> Lambda[Python Lambda]
    Lambda --> DB[(DynamoDB)]
    Lambda --> Logs[CloudWatch]
    Schedule[EventBridge] --> Report[Report Lambda]
    Report --> DB
    Report --> S3[(S3 reports)]
```

## What it does

- Accepts deployment results through an HTTP API.
- Stores the deployment history in DynamoDB.
- Returns recent deployments and failed deployments.
- Sends Lambda and API Gateway logs to CloudWatch.
- Creates a CloudWatch alarm when the API Lambda reports an error.
- Saves a daily JSON report in a private S3 bucket.
- Creates the AWS infrastructure with Terraform.
- Runs tests and Terraform checks with GitHub Actions.

The `/health` endpoint is public. The other endpoints use AWS IAM authorization and require a
signed AWS request.

## Tech stack

- Python 3.12
- AWS Lambda
- API Gateway
- DynamoDB
- CloudWatch
- S3
- EventBridge
- Terraform
- GitHub Actions
- Pytest and Ruff

## API endpoints

| Method | Path | Description | Authorization |
| --- | --- | --- | --- |
| `GET` | `/health` | Check whether the API is running | Public |
| `POST` | `/deployments` | Save a deployment result | AWS IAM |
| `GET` | `/deployments?limit=20` | Get recent deployments | AWS IAM |
| `GET` | `/deployments/{id}` | Get one deployment | AWS IAM |
| `GET` | `/failures?limit=20` | Get recent failed deployments | AWS IAM |

Example request:

```json
{
  "application": "payment-api",
  "version": "1.4.2",
  "environment": "test",
  "status": "failed",
  "message": "Lambda package could not be deployed"
}
```

Supported environments: `dev`, `test`, `staging`, `production`

Supported statuses: `running`, `succeeded`, `failed`

## Run the project checks

Create a virtual environment in PyCharm or from the terminal, then install the development
dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the Python tests and lint check:

```bash
pytest
ruff check src tests
```

Check the Terraform files:

```bash
terraform fmt -check -recursive
terraform -chdir=terraform init -backend=false
terraform -chdir=terraform validate
```

## Deploy to AWS

You need Terraform 1.10 or newer, AWS CLI, and an AWS account with permission to create the
services used by the project.

First, create the S3 bucket used for Terraform state:

```bash
terraform -chdir=terraform/bootstrap init
terraform -chdir=terraform/bootstrap apply
terraform -chdir=terraform/bootstrap output -raw state_bucket
```

Use the returned bucket name when initializing the main configuration:

```bash
terraform -chdir=terraform init \
  -backend-config="bucket=YOUR_STATE_BUCKET" \
  -backend-config="key=release-watch/dev/terraform.tfstate" \
  -backend-config="region=eu-central-1" \
  -backend-config="encrypt=true" \
  -backend-config="use_lockfile=true"
```

Review and create the resources:

```bash
terraform -chdir=terraform plan
terraform -chdir=terraform apply
```

Get the API address:

```bash
terraform -chdir=terraform output -raw api_endpoint
```

Test the public health endpoint:

```bash
curl "YOUR_API_URL/health"
```

The protected endpoints need an AWS Signature Version 4 request. For example, they can be called
with `awscurl` using credentials from the AWS CLI configuration:

```bash
python -m pip install awscurl
awscurl --service execute-api --region eu-central-1 \
  -X POST -H "Content-Type: application/json" \
  -d @examples/deployment-event.json \
  "YOUR_API_URL/deployments"
```

## GitHub Actions

The CI workflow runs the Python tests, Ruff, Terraform format check, and Terraform validation for
pushes and pull requests.

The deployment workflow is manual. It uses GitHub OIDC instead of saved AWS access keys. It needs
these repository secrets:

- `AWS_DEPLOY_ROLE_ARN`
- `TF_STATE_BUCKET`

## Removing the AWS resources

The project can create AWS charges, so I remove the resources when I am not using them:

```bash
terraform -chdir=terraform destroy
```

The report bucket must be empty before Terraform can delete it. I keep the separate state bucket
until I am sure that it is not being used by another Terraform configuration.

## Ideas for the next version

- Send an SNS notification when a deployment fails.
- Add filtering by application and environment.
- Add a small page for viewing deployment history.
- Add more tests for AWS error cases.
