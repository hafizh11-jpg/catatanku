# Load balancer HTTPS global -> serverless NEG -> Cloud Run, dengan WAF.
resource "google_compute_global_address" "app" {
  name = "${var.app_name}-ip"
}

resource "google_compute_region_network_endpoint_group" "serverless_neg" {
  name                  = "${var.app_name}-neg"
  region                = var.region
  network_endpoint_type = "SERVERLESS"

  cloud_run {
    service = google_cloud_run_v2_service.app.name
  }
}

resource "google_compute_backend_service" "app" {
  name                  = "${var.app_name}-backend"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  protocol              = "HTTP"
  security_policy       = google_compute_security_policy.waf.id

  backend {
    group = google_compute_region_network_endpoint_group.serverless_neg.id
  }

  log_config {
    enable      = true
    sample_rate = 1.0
  }
}

resource "google_compute_url_map" "app" {
  name            = "${var.app_name}-urlmap"
  default_service = google_compute_backend_service.app.id
}

resource "google_compute_target_http_proxy" "app" {
  name    = "${var.app_name}-http-proxy"
  url_map = google_compute_url_map.app.id
}

resource "google_compute_global_forwarding_rule" "http" {
  name       = "${var.app_name}-http"
  target     = google_compute_target_http_proxy.app.id
  port_range = "80"
  ip_address = google_compute_global_address.app.address
}

# --- HTTPS (opsional, aktif bila domain_name diisi) ------------------------
resource "google_compute_managed_ssl_certificate" "app" {
  count = var.domain_name == "" ? 0 : 1
  name  = "${var.app_name}-cert"

  managed {
    domains = [var.domain_name]
  }
}

resource "google_compute_target_https_proxy" "app" {
  count            = var.domain_name == "" ? 0 : 1
  name             = "${var.app_name}-https-proxy"
  url_map          = google_compute_url_map.app.id
  ssl_certificates = [google_compute_managed_ssl_certificate.app[0].id]
}

resource "google_compute_global_forwarding_rule" "https" {
  count      = var.domain_name == "" ? 0 : 1
  name       = "${var.app_name}-https"
  target     = google_compute_target_https_proxy.app[0].id
  port_range = "443"
  ip_address = google_compute_global_address.app.address
}
