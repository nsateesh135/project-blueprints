terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
  backend "s3" {
    bucket = "CHANGE-ME-tfstate"
    key    = "{{project_slug}}/terraform.tfstate"
    region = "eu-west-2"
  }
}

provider "aws" { region = var.region }

resource "aws_s3_bucket" "raw" { bucket = "${var.prefix}-{{project_slug}}-raw" }

resource "aws_ecr_repository" "pipeline" { name = "{{project_slug}}" }

resource "aws_iam_role" "pipeline" {
  name = "{{project_slug}}-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "lambda.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}

resource "aws_lambda_function" "pipeline" {
  function_name = "{{project_slug}}"
  role          = aws_iam_role.pipeline.arn
  package_type  = "Image"
  image_uri     = var.image
  timeout       = 900
  environment { variables = { ENV = var.env } }
}

resource "aws_scheduler_schedule" "daily" {
  name                = "{{project_slug}}-daily"
  schedule_expression = "cron(0 6 * * ? *)"
  flexible_time_window { mode = "OFF" }
  target {
    arn      = aws_lambda_function.pipeline.arn
    role_arn = var.scheduler_role_arn
    retry_policy { maximum_retry_attempts = 2 }
  }
}

resource "aws_cloudwatch_metric_alarm" "errors" {
  alarm_name          = "{{project_slug}}-errors"
  namespace           = "AWS/Lambda"
  metric_name         = "Errors"
  dimensions          = { FunctionName = aws_lambda_function.pipeline.function_name }
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  alarm_actions       = var.alarm_topic_arns
}
