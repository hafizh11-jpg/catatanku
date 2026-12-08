# Bucket untuk file unggahan pengguna: privat, terenkripsi CMEK, dengan versioning.
resource "google_storage_bucket" "uploads" {
  name                        = "${var.project_id}-${var.app_name}-uploads"
  location                    = var.region
  force_destroy               = false
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  encryption {
    default_kms_key_name = google_kms_crypto_key.data.id
  }

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type = "Delete"
    }
  }

  labels = {
    environment = var.environment
    managed_by  = "terraform"
  }

  depends_on = [google_project_service.services]
}
