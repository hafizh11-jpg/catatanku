# WAF Cloud Armor: aturan OWASP CRS + rate limiting + adaptive protection.
resource "google_compute_security_policy" "waf" {
  name        = "${var.app_name}-waf"
  description = "WAF CatatanKu - OWASP CRS, rate limit, L7 DDoS"

  advanced_options_config {
    json_parsing = "STANDARD"
    log_level    = "VERBOSE"
  }

  adaptive_protection_config {
    layer_7_ddos_defense_config {
      enable = true
    }
  }

  # --- OWASP Managed Rules (preconfigured WAF) -----------------------------
  dynamic "rule" {
    for_each = {
      sqli             = { priority = 1000, expr = "evaluatePreconfiguredWaf('sqli-v33-stable')", desc = "SQL Injection" }
      xss              = { priority = 1010, expr = "evaluatePreconfiguredWaf('xss-v33-stable')", desc = "Cross-Site Scripting" }
      lfi              = { priority = 1020, expr = "evaluatePreconfiguredWaf('lfi-v33-stable')", desc = "Local File Inclusion" }
      rfi              = { priority = 1030, expr = "evaluatePreconfiguredWaf('rfi-v33-stable')", desc = "Remote File Inclusion" }
      rce              = { priority = 1040, expr = "evaluatePreconfiguredWaf('rce-v33-stable')", desc = "Remote Code Execution" }
      php              = { priority = 1050, expr = "evaluatePreconfiguredWaf('php-v33-stable')", desc = "PHP Injection" }
      scanner          = { priority = 1060, expr = "evaluatePreconfiguredWaf('scannerdetection-v33-stable')", desc = "Scanner Detection" }
      protocol_attack  = { priority = 1070, expr = "evaluatePreconfiguredWaf('protocolattack-v33-stable')", desc = "Protocol Attack" }
      session_fixation = { priority = 1080, expr = "evaluatePreconfiguredWaf('sessionfixation-v33-stable')", desc = "Session Fixation" }
    }
    content {
      action      = "deny(403)"
      priority    = rule.value.priority
      description = "OWASP CRS - ${rule.value.desc}"
      match {
        expr {
          expression = rule.value.expr
        }
      }
    }
  }

  # --- Rate limiting: 100 request/menit per IP, ban 10 menit ---------------
  rule {
    action      = "rate_based_ban"
    priority    = 2000
    description = "Rate limit 100 req/menit per IP"

    match {
      versioned_expr = "SRC_IPS_V1"
      config {
        src_ip_ranges = ["*"]
      }
    }

    rate_limit_options {
      conform_action = "allow"
      exceed_action  = "deny(429)"
      enforce_on_key = "IP"

      ban_duration_sec = 600

      rate_limit_threshold {
        count        = 100
        interval_sec = 60
      }
    }
  }

  # --- Default allow -------------------------------------------------------
  rule {
    action      = "allow"
    priority    = 2147483647
    description = "Default allow"
    match {
      versioned_expr = "SRC_IPS_V1"
      config {
        src_ip_ranges = ["*"]
      }
    }
  }

  depends_on = [google_project_service.services]
}
