variable "region" {
  type    = string
  default = "eu-west-2"
}
variable "env" { type = string }
variable "image" { type = string }
variable "vpc_id" { type = string }
variable "public_subnet_ids" { type = list(string) }
variable "private_subnet_ids" { type = list(string) }
variable "alb_security_group_id" { type = string }
variable "app_security_group_id" { type = string }
variable "certificate_arn" { type = string }
variable "min_tasks" {
  type    = number
  default = 1
}
variable "max_tasks" {
  type    = number
  default = 4
}
variable "alarm_topic_arns" {
  type    = list(string)
  default = []
}
