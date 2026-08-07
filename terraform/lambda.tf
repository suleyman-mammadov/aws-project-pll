resource "aws_cloudwatch_log_group" "api_lambda" {
  name              = "/aws/lambda/${local.name_prefix}-api"
  retention_in_days = var.log_retention_days
}

resource "aws_cloudwatch_log_group" "report_lambda" {
  name              = "/aws/lambda/${local.name_prefix}-daily-report"
  retention_in_days = var.log_retention_days
}

resource "aws_lambda_function" "api" {
  function_name    = "${local.name_prefix}-api"
  role             = aws_iam_role.api_lambda.arn
  runtime          = "python3.12"
  handler          = "api_handler.lambda_handler"
  filename         = data.archive_file.lambda_bundle.output_path
  source_code_hash = data.archive_file.lambda_bundle.output_base64sha256
  memory_size      = 256
  timeout          = 10
  architectures    = ["x86_64"]

  environment {
    variables = {
      TABLE_NAME = aws_dynamodb_table.deployments.name
    }
  }

  depends_on = [
    aws_cloudwatch_log_group.api_lambda,
    aws_iam_role_policy_attachment.api_basic_execution,
    aws_iam_role_policy.api_data_access,
  ]
}

resource "aws_lambda_function" "daily_report" {
  function_name    = "${local.name_prefix}-daily-report"
  role             = aws_iam_role.report_lambda.arn
  runtime          = "python3.12"
  handler          = "report_handler.lambda_handler"
  filename         = data.archive_file.lambda_bundle.output_path
  source_code_hash = data.archive_file.lambda_bundle.output_base64sha256
  memory_size      = 256
  timeout          = 30
  architectures    = ["x86_64"]

  environment {
    variables = {
      TABLE_NAME    = aws_dynamodb_table.deployments.name
      REPORT_BUCKET = aws_s3_bucket.reports.bucket
    }
  }

  depends_on = [
    aws_cloudwatch_log_group.report_lambda,
    aws_iam_role_policy_attachment.report_basic_execution,
    aws_iam_role_policy.report_data_access,
  ]
}
