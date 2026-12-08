# Registry image aplikasi, dienkripsi dengan CMEK.
resource "google_artifact_registry_repository" "app" {
  location      = var.region
  repository_id = var.app_name
  description   = "Image container CatatanKu"
  format        = "DOCKER"
  kms_key_name  = google_kms_crypto_key.data.id
  labels = {
    environment = var.environment
    managed_by  = "terraform"
  }

  # Bersihkan image lama agar biaya dan serangan supply chain berkurang.
  cleanup_policy_dry_run = false

  cleanup_policies {
    id     = "hapus-untagged-lama"
    action = "DELETE"
    condition {
      tag_state  = "UNTAGGED"
      older_than = "1209600s" # 14 hari
    }
  }

  cleanup_policies {
    id     = "simpan-10-terbaru"
    action = "KEEP"
    most_recent_versions {
      keep_count = 10
    }
  }

  depends_on = [google_project_service.services]
}
