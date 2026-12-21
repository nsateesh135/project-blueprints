variable "project_id" { type = string }
variable "region" {
  type    = string
  default = "europe-west2"
}
variable "env" {
  type        = string
  description = "staging | prod"
}
variable "image" {
  type        = string
  description = "Initial image; later deploys come from CI"
}
variable "min_instances" {
  type    = number
  default = 0   # prod: 1 to avoid cold starts
}
variable "max_instances" {
  type    = number
  default = 5
}
variable "error_threshold_per_min" {
  type    = number
  default = 1
}
variable "notification_channels" {
  type    = list(string)
  default = []
}
