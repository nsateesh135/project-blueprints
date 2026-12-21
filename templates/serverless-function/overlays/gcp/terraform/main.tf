terraform {
  required_version = ">= 1.6"
  required_providers {
    google  = { source = "hashicorp/google", version = "~> 6.0" }
    archive = { source = "hashicorp/archive", version = "~> 2.0" }
  }
  backend "gcs" {
    bucket = "CHANGE-ME-tfstate"
    prefix = "{{project_slug}}"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

data "google_project" "this" {}

locals { name = "{{project_slug}}" }

# ---- identity: one SA for the function, one for Pub/Sub push auth
resource "google_service_account" "fn" {
  account_id   = "${local.name}-fn"
  display_name = "{{project_name}} function"
}

resource "google_service_account" "invoker" {
  account_id   = "${local.name}-invoker"
  display_name = "{{project_name}} Pub/Sub push invoker"
}

# ---- source
resource "google_storage_bucket" "source" {
  name                        = "${var.project_id}-${local.name}-src"
  location                    = var.region
  uniform_bucket_level_access = true
}

data "archive_file" "src" {
  type        = "zip"
  source_dir  = "${path.module}/../build"   # make package
  output_path = "${path.module}/.build/src.zip"
}

resource "google_storage_bucket_object" "src" {
  name   = "src-${data.archive_file.src.output_md5}.zip"
  bucket = google_storage_bucket.source.name
  source = data.archive_file.src.output_path
}

# ---- function (HTTP; private — only the push SA may invoke)
resource "google_cloudfunctions2_function" "fn" {
  name     = local.name
  location = var.region
  build_config {
    runtime     = "python312"
    entry_point = "handler"
    source {
      storage_source {
        bucket = google_storage_bucket.source.name
        object = google_storage_bucket_object.src.name
      }
    }
  }
  service_config {
    service_account_email = google_service_account.fn.email
    timeout_seconds       = 300
    available_memory      = "512Mi"
    max_instance_count    = 5
    ingress_settings      = "ALLOW_ALL"   # auth enforced by IAM below
    environment_variables = { ENV = var.env, TARGET = var.target }
  }
}

resource "google_cloud_run_service_iam_member" "invoker" {
  location = var.region
  service  = google_cloudfunctions2_function.fn.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.invoker.email}"
}

# ---- events: topic → push subscription (retries + DLQ) → function
resource "google_pubsub_topic" "events" { name = local.name }
resource "google_pubsub_topic" "dlq" { name = "${local.name}-dlq" }

resource "google_pubsub_subscription" "dlq" {
  name  = "${local.name}-dlq-sub"
  topic = google_pubsub_topic.dlq.id
}

resource "google_pubsub_subscription" "push" {
  name                 = "${local.name}-push"
  topic                = google_pubsub_topic.events.id
  ack_deadline_seconds = 300
  push_config {
    push_endpoint = google_cloudfunctions2_function.fn.service_config[0].uri
    oidc_token { service_account_email = google_service_account.invoker.email }
  }
  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }
  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.dlq.id
    max_delivery_attempts = 5
  }
}

# Pub/Sub service agent must be able to publish to the DLQ and ack the source subscription
resource "google_pubsub_topic_iam_member" "dlq_publisher" {
  topic  = google_pubsub_topic.dlq.id
  role   = "roles/pubsub.publisher"
  member = "serviceAccount:service-${data.google_project.this.number}@gcp-sa-pubsub.iam.gserviceaccount.com"
}

resource "google_pubsub_subscription_iam_member" "dlq_subscriber" {
  subscription = google_pubsub_subscription.push.id
  role         = "roles/pubsub.subscriber"
  member       = "serviceAccount:service-${data.google_project.this.number}@gcp-sa-pubsub.iam.gserviceaccount.com"
}

# ---- schedule (remove if triggered by something else)
resource "google_cloud_scheduler_job" "daily" {
  name     = "${local.name}-daily"
  schedule = var.schedule
  region   = var.region
  pubsub_target {
    topic_name = google_pubsub_topic.events.id
    data       = base64encode(jsonencode({ trigger = "schedule" }))
  }
}

# ---- alerting
resource "google_monitoring_alert_policy" "errors" {
  display_name = "${local.name} errors"
  combiner     = "OR"
  conditions {
    display_name = "function logged errors"
    condition_matched_log {
      filter = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"${local.name}\" AND severity>=ERROR"
    }
  }
  alert_strategy {
    notification_rate_limit { period = "3600s" }
  }
  notification_channels = var.notification_channels
}

resource "google_monitoring_alert_policy" "dlq" {
  display_name = "${local.name} DLQ has messages"
  combiner     = "OR"
  conditions {
    display_name = "undelivered messages in DLQ"
    condition_threshold {
      filter          = "metric.type=\"pubsub.googleapis.com/subscription/num_undelivered_messages\" AND resource.type=\"pubsub_subscription\" AND resource.label.subscription_id=\"${google_pubsub_subscription.dlq.name}\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0
      duration        = "300s"
      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_MAX"
      }
    }
  }
  notification_channels = var.notification_channels
}
