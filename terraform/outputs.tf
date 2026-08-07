output "api_endpoint" {
  description = "Base URL for the ReleaseWatch HTTP API."
  value       = aws_apigatewayv2_api.release_watch.api_endpoint
}

output "health_endpoint" {
  description = "Public endpoint used for a simple health check."
  value       = "${aws_apigatewayv2_api.release_watch.api_endpoint}/health"
}

output "deployment_table" {
  description = "DynamoDB table that stores deployment records."
  value       = aws_dynamodb_table.deployments.name
}

output "report_bucket" {
  description = "Private S3 bucket for daily JSON reports."
  value       = aws_s3_bucket.reports.bucket
}
