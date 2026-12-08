# Cloud Run: hanya menerima trafik dari load balancer internal (Cloud Armor).
resource "google_cloud_run_v2_service" "app" {
  name        = var.app_name
  location    = var.region
  description = "CatatanKu - environment ${var.environment}"
  ingress     = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"
  labels = {
    environment = var.environment
    managed_by  = "terraform"
  }

  template {
    service_account = google_service_account.runtime.email

    scaling {
      min_instance_count = 0
      max_instance_count = 3
    }

    containers {
      image = var.container_image

      ports {
        container_port = 5000
      }

      env {
        name = "SECRET_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.flask_secret.secret_id
            version = "latest"
          }
        }
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        cpu_idle = true
      }
    }

    timeout = "60s"
  }

  # Image diperbarui oleh pipeline deploy, bukan Terraform.
  lifecycle {
    ignore_changes = [
      template[0].containers[0].image,
      client,
      client_version,
    ]
  }

  depends_on = [google_project_service.services]
}

# Cloud Run butuh invoker allUsers agar LB dapat meneruskan request.
# Akses langsung tetap ditolak karena ingress dibatasi load balancer,
# dan semua trafik masuk melewati Cloud Armor (WAF).
resource "google_cloud_run_v2_service_iam_member" "lb_invoker" {
  location = var.region
  name     = google_cloud_run_v2_service.app.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
