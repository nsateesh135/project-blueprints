variable "region" {
  type    = string
  default = "eu-west-2"
}
variable "env" {
  type    = string
  default = "prod"
}
variable "image" { type = string }
variable "target" { type = string }
variable "schedule" {
  type    = string
  default = "cron(0 6 * * ? *)"
}
variable "alarm_topic_arns" {
  type    = list(string)
  default = []
}
