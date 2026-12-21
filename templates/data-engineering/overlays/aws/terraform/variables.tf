variable "region" {
  type    = string
  default = "eu-west-2"
}
variable "prefix" { type = string }
variable "env" {
  type    = string
  default = "prod"
}
variable "image" { type = string }
variable "scheduler_role_arn" { type = string }
variable "alarm_topic_arns" {
  type    = list(string)
  default = []
}
