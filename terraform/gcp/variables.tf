variable "project_id" {
  description = "ID project GCP (contoh: kamcloud-230511096)."
  type        = string
}

variable "region" {
  description = "Region GCP untuk Cloud Run, Artifact Registry, dan KMS."
  type        = string
  default     = "asia-southeast2" # Jakarta
}

variable "app_name" {
  description = "Nama aplikasi / prefix resource."
  type        = string
  default     = "catatanku"
}

variable "github_repo" {
  description = "Repositori GitHub yang diizinkan memakai Workload Identity Federation (owner/repo)."
  type        = string
}

variable "container_image" {
  description = "Image container aplikasi di Artifact Registry."
  type        = string
  default     = "asia-southeast2-docker.pkg.dev/PROJECT/catatanku/catatanku:latest"
}

variable "domain_name" {
  description = "Domain untuk HTTPS (kosongkan untuk hanya HTTP pada staging)."
  type        = string
  default     = ""
}

variable "environment" {
  description = "Nama environment (staging/production) untuk label."
  type        = string
  default     = "staging"
}
