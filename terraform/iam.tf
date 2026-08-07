data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "api_lambda" {
  name               = "${local.name_prefix}-api-lambda"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role" "report_lambda" {
  name               = "${local.name_prefix}-report-lambda"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role_policy_attachment" "api_basic_execution" {
  role       = aws_iam_role.api_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_role_policy_attachment" "report_basic_execution" {
  role       = aws_iam_role.report_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

data "aws_iam_policy_document" "api_data_access" {
  statement {
    sid = "DeploymentTableAccess"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:Query",
    ]
    resources = [
      aws_dynamodb_table.deployments.arn,
      "${aws_dynamodb_table.deployments.arn}/index/*",
    ]
  }
}

resource "aws_iam_role_policy" "api_data_access" {
  name   = "deployment-table-access"
  role   = aws_iam_role.api_lambda.id
  policy = data.aws_iam_policy_document.api_data_access.json
}

data "aws_iam_policy_document" "report_data_access" {
  statement {
    sid       = "ReadDeploymentTable"
    actions   = ["dynamodb:Query"]
    resources = ["${aws_dynamodb_table.deployments.arn}/index/record-type-created-at-index"]
  }

  statement {
    sid       = "WriteDailyReports"
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.reports.arn}/reports/*"]
  }
}

resource "aws_iam_role_policy" "report_data_access" {
  name   = "daily-report-access"
  role   = aws_iam_role.report_lambda.id
  policy = data.aws_iam_policy_document.report_data_access.json
}
