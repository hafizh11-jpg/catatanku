terraform {
  required_version = ">= 1.6.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # State disimpan di GCS agar aman dan bisa dipakai bersama.
  # Isi saat init:
  #   terraform init -backend-config="bucket=<nama-bucket>" -backend-config="prefix=catatanku"
  backend "gcs" {}
}

provider "google" {
  project = var.project_id
  region  = var.region
}
