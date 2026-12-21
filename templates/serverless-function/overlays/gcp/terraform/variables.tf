variable "project_id" { type = string }
variable "region" {
  type    = string
  default = "europe-west2"
}
variable "env" {
  type    = string
  default = "prod"
}
variable "target" {
  type        = string
  description = "Output table / bucket passed as TARGET"
}
variable "schedule" {
  type    = string
  default = "0 6 * * *"
}
variable "notification_channels" {
  type    = list(string)
  default = []
}
