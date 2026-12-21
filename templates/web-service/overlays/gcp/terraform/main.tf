terraform {
  required_version = ">= 1.6"
  required_providers {
    google = { source = "hashicorp/google", version = "~> 6.0" }
  }
  backend "gcs" {
    bucket = "CHANGE-ME-tfstate"
    prefix = "{{project_slug}}"   # use a workspace or prefix per env: staging / prod
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

locals { name = "{{project_slug}}-${var.env}" }

resource "google_service_account" "app" {
  account_id   = substr(local.name, 0, 28)
  display_name = "{{project_name}} (${var.env})"
}

# Secret values are added out of band: gcloud secrets versions add ... (never in Terraform state)
resource "google_secret_manager_secret" "database_url" {
  secret_id = "${local.name}-database-url"
  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_iam_member" "app_reads_db_url" {
  secret_id = google_secret_manager_secret.database_url.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.app.email}"
}

resource "google_project_iam_member" "cloudsql_client" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.app.email}"
}

# Cloud SQL: add google_sql_database_instance (POSTGRES_16, backups + PITR on) or reference an existing one.

resource "google_cloud_run_v2_service" "app" {
  name     = local.name
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    service_account = google_service_account.app.email
    scaling {
      min_instance_count = var.min_instances
      max_instance_count = var.max_instances   # also caps DB connections
    }
    containers {
      image = var.image
      ports { container_port = 8080 }
      resources {
        limits = { cpu = "1", memory = "512Mi" }
      }
      env {
        name  = "ENV"
        value = var.env
      }
      env {
        name = "DATABASE_URL"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.database_url.secret_id
            version = "latest"
          }
        }
      }
      startup_probe {
        http_get { path = "/health" }
      }
      liveness_probe {
        http_get { path = "/health" }
      }
    }
  }

  lifecycle {
    ignore_changes = [template[0].containers[0].image, client, client_version]  # CI deploys new images
  }
}

resource "google_monitoring_uptime_check_config" "health" {
  display_name = "${local.name} /health"
  timeout      = "10s"
  period       = "60s"
  http_check {
    path    = "/health"
    use_ssl = true
    port    = 443
  }
  monitored_resource {
    type = "uptime_url"
    labels = {
      project_id = var.project_id
      host       = trimprefix(google_cloud_run_v2_service.app.uri, "https://")
    }
  }
}

resource "google_monitoring_alert_policy" "down" {
  display_name = "${local.name} is down"
  combiner     = "OR"
  conditions {
    display_name = "uptime check failing"
    condition_threshold {
      filter          = "metric.type=\"monitoring.googleapis.com/uptime_check/check_passed\" AND resource.type=\"uptime_url\" AND metric.label.check_id=\"${google_monitoring_uptime_check_config.health.uptime_check_id}\""
      comparison      = "COMPARISON_LT"
      threshold_value = 1
      duration        = "120s"
      aggregations {
        alignment_period     = "60s"
        per_series_aligner   = "ALIGN_NEXT_OLDER"
        cross_series_reducer = "REDUCE_COUNT_FALSE"
        group_by_fields      = ["resource.label.host"]
      }
      trigger { count = 1 }
    }
  }
  notification_channels = var.notification_channels
}

resource "google_monitoring_alert_policy" "errors" {
  display_name = "${local.name} 5xx rate"
  combiner     = "OR"
  conditions {
    display_name = "5xx responses > threshold"
    condition_threshold {
      filter          = "metric.type=\"run.googleapis.com/request_count\" AND resource.type=\"cloud_run_revision\" AND resource.label.service_name=\"${local.name}\" AND metric.label.response_code_class=\"5xx\""
      comparison      = "COMPARISON_GT"
      threshold_value = var.error_threshold_per_min
      duration        = "300s"
      aggregations {
        alignment_period   = "60s"
        per_series_aligner = "ALIGN_RATE"
      }
    }
  }
  notification_channels = var.notification_channels
}

output "url" { value = google_cloud_run_v2_service.app.uri }
