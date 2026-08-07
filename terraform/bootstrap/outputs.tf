output "state_bucket" {
  description = "S3 bucket used by the main Terraform configuration."
  value       = aws_s3_bucket.terraform_state.bucket
}
