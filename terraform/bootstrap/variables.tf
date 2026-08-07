variable "aws_region" {
  type    = string
  default = "eu-central-1"
}

variable "bucket_prefix" {
  description = "Prefix used for the account-specific Terraform state bucket."
  type        = string
  default     = "release-watch-tf-state"
}
