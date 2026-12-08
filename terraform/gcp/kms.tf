# Enkripsi at-rest dengan Customer-Managed Encryption Key (CMEK).
resource "google_kms_key_ring" "main" {
  name     = "${var.app_name}-keyring"
  location = var.region

  depends_on = [google_project_service.services]
}

resource "google_kms_crypto_key" "data" {
  name            = "${var.app_name}-data-key"
  key_ring        = google_kms_key_ring.main.id
  purpose         = "ENCRYPT_DECRYPT"
  rotation_period = "7776000s" # rotasi otomatis setiap 90 hari

  lifecycle {
    prevent_destroy = true
  }
}

# Service agent GCP membutuhkan izin memakai kunci untuk enkripsi resource.
locals {
  kms_service_agents = {
    artifact_registry = "serviceAccount:service-${data.google_project.project.number}@gcp-sa-artifactregistry.iam.gserviceaccount.com"
    secret_manager    = "serviceAccount:service-${data.google_project.project.number}@gcp-sa-secretmanager.iam.gserviceaccount.com"
    cloud_run         = "serviceAccount:service-${data.google_project.project.number}@serverless-robot-prod.iam.gserviceaccount.com"
  }
}

resource "google_kms_crypto_key_iam_member" "service_agents" {
  for_each = local.kms_service_agents

  crypto_key_id = google_kms_crypto_key.data.id
  role          = "roles/cloudkms.cryptoKeyEncrypterDecrypter"
  member        = each.value
}
