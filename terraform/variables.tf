variable "aws_region" {
  description = "AWS region used for the project."
  type        = string
  default     = "eu-central-1"
}

variable "project_name" {
  description = "Short lowercase name used in AWS resource names."
  type        = string
  default     = "release-watch"

  validation {
    condition     = can(regex("^[a-z0-9-]{3,24}$", var.project_name))
    error_message = "project_name must contain 3-24 lowercase letters, numbers, or hyphens."
  }
}

variable "environment" {
  description = "Environment name added to resource names and tags."
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "test", "staging", "production"], var.environment)
    error_message = "environment must be dev, test, staging, or production."
  }
}

variable "log_retention_days" {
  description = "Number of days to keep CloudWatch logs."
  type        = number
  default     = 14
}

variable "report_retention_days" {
  description = "Number of days to keep generated S3 reports."
  type        = number
  default     = 30
}
