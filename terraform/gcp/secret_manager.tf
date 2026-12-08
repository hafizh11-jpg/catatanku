# Secret disimpan di Secret Manager dengan CMEK, bukan di source code.
resource "random_password" "flask_secret" {
  length  = 48
  special = true
}

resource "google_secret_manager_secret" "flask_secret" {
  secret_id = "flask-secret-key"

  replication {
    user_managed {
      replicas {
        location = var.region
        customer_managed_encryption {
          kms_key_name = google_kms_crypto_key.data.id
        }
      }
    }
  }

  labels = {
    environment = var.environment
    managed_by  = "terraform"
  }

  depends_on = [google_project_service.services]
}

resource "google_secret_manager_secret_version" "flask_secret" {
  secret      = google_secret_manager_secret.flask_secret.id
  secret_data = random_password.flask_secret.result
}
