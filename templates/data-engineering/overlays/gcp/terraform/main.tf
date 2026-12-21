terraform {
  required_version = ">= 1.6"
  required_providers {
    google = { source = "hashicorp/google", version = "~> 6.0" }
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

resource "google_service_account" "pipeline" {
  account_id   = "{{project_slug}}-sa"
  display_name = "{{project_name}} pipeline"
}

resource "google_bigquery_dataset" "target" {
  dataset_id = var.dataset_id
  location   = var.region
}

resource "google_bigquery_dataset_iam_member" "writer" {
  dataset_id = google_bigquery_dataset.target.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.pipeline.email}"
}

resource "google_cloud_run_v2_job" "pipeline" {
  name     = "{{project_slug}}"
  location = var.region
  template {
    template {
      service_account = google_service_account.pipeline.email
      max_retries     = 2
      containers {
        image = var.image
        env {
          name  = "ENV"
          value = var.env
        }
      }
    }
  }
}

# Simple scheduling without Composer. Remove if dags/ is used instead.
resource "google_cloud_scheduler_job" "daily" {
  name     = "{{project_slug}}-daily"
  schedule = "0 6 * * *"
  region   = var.region
  http_target {
    http_method = "POST"
    uri         = "https://run.googleapis.com/v2/projects/${var.project_id}/locations/${var.region}/jobs/${google_cloud_run_v2_job.pipeline.name}:run"
    oauth_token { service_account_email = google_service_account.pipeline.email }
  }
}

resource "google_monitoring_alert_policy" "job_failed" {
  display_name = "{{project_slug}} job failed"
  combiner     = "OR"
  conditions {
    display_name = "Cloud Run job execution failed"
    condition_matched_log {
      filter = "resource.type=\"cloud_run_job\" AND resource.labels.job_name=\"{{project_slug}}\" AND severity>=ERROR"
    }
  }
  alert_strategy {
    notification_rate_limit { period = "3600s" }
  }
  notification_channels = var.notification_channels
}
