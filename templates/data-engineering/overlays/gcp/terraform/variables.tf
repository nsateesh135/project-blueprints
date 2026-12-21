variable "project_id" { type = string }
variable "region" {
  type    = string
  default = "europe-west2"
}
variable "env" {
  type    = string
  default = "prod"
}
variable "dataset_id" { type = string }
variable "image" { type = string }
variable "notification_channels" {
  type    = list(string)
  default = []
}
