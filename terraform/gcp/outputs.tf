output "load_balancer_ip" {
  description = "IP publik load balancer (akses aplikasi lewat WAF)."
  value       = google_compute_global_address.app.address
}

output "cloud_run_url" {
  description = "URL internal Cloud Run (tidak boleh diakses publik)."
  value       = google_cloud_run_v2_service.app.uri
}

output "artifact_registry" {
  description = "Path Artifact Registry untuk push image."
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.app.repository_id}"
}

output "workload_identity_provider" {
  description = "Nilai GCP_WORKLOAD_IDENTITY_PROVIDER untuk GitHub Actions."
  value       = google_iam_workload_identity_pool_provider.github.name
}

output "deployer_service_account" {
  description = "Nilai GCP_SERVICE_ACCOUNT untuk GitHub Actions deploy."
  value       = google_service_account.deployer.email
}

output "terraform_service_account" {
  description = "Service account untuk pipeline Terraform."
  value       = google_service_account.terraform.email
}

output "kms_key" {
  description = "Kunci CMEK untuk enkripsi data."
  value       = google_kms_crypto_key.data.id
}

output "uploads_bucket" {
  description = "Bucket penyimpanan file unggahan."
  value       = google_storage_bucket.uploads.name
}
