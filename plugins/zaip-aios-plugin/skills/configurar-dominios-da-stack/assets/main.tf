terraform {
  required_version = ">= 1.7, < 2.0"
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "= 5.24.0"
    }
  }
}

variable "account_id" { type = string }
variable "zone_id" { type = string }
variable "origin_ip" {
  type    = string
  default = null
  validation {
    condition     = var.origin_ip == null || can(cidrhost(format("%s/%d", var.origin_ip, strcontains(var.origin_ip, ":") ? 128 : 32), 0))
    error_message = "Use o endereço IP da VPS contratada."
  }
}
variable "operator_emails" {
  type    = set(string)
  default = []
  validation {
    condition     = alltrue([for v in var.operator_emails : can(regex("^[^@ ]+@[^@ ]+\\.[^@ ]+$", v))])
    error_message = "Informe ao menos um operador permitido no Cloudflare Access."
  }
}

locals {
  plan     = jsondecode(file("${path.module}/map.json"))
  hosts    = { for k, r in local.plan.hosts : k => r if r.manage }
  front    = { for k, r in local.hosts : k => r if r.origin == "pages" }
  backend  = { for k, r in local.hosts : k => r if r.origin == "vps" }
  guarded  = { for k, r in local.hosts : k => r if r.access == "operator" }
  docs     = local.plan.docs_only || contains(keys(local.hosts), "api")
  projects = merge({ for k, r in local.front : k => r.project }, local.docs ? { docs = local.plan.docs_project } : {})
}

resource "cloudflare_pages_project" "site" {
  for_each          = local.projects
  account_id        = var.account_id
  name              = each.value
  production_branch = each.key == "beta" ? "beta" : "main"
  lifecycle { prevent_destroy = true }
}
resource "cloudflare_pages_domain" "custom" {
  for_each     = local.front
  account_id   = var.account_id
  project_name = cloudflare_pages_project.site[each.key].name
  name         = each.value.host
  lifecycle { prevent_destroy = true }
}
resource "cloudflare_zero_trust_access_policy" "operators" {
  count      = length(local.guarded) == 0 ? 0 : 1
  account_id = var.account_id
  name       = "${local.plan.prefix}-operadores"
  decision   = "allow"
  lifecycle {
    precondition {
      condition     = length(var.operator_emails) > 0
      error_message = "Defina operadores para os serviços restritos."
    }
  }
  include = [for addr in sort(tolist(var.operator_emails)) : { email = { email = addr } }]
}
resource "cloudflare_zero_trust_access_application" "guard" {
  for_each         = local.guarded
  account_id       = var.account_id
  name             = "${local.plan.prefix}-${each.key}"
  type             = "self_hosted"
  domain           = each.value.host
  session_duration = "8h"
  policies         = [{ id = cloudflare_zero_trust_access_policy.operators[0].id, precedence = 1 }]
}
resource "cloudflare_dns_record" "pages" {
  for_each   = local.front
  zone_id    = var.zone_id
  name       = cloudflare_pages_domain.custom[each.key].name
  type       = "CNAME"
  content    = cloudflare_pages_project.site[each.key].subdomain
  ttl        = 1
  proxied    = true
  depends_on = [cloudflare_zero_trust_access_application.guard]
  lifecycle { prevent_destroy = true }
}
resource "cloudflare_zero_trust_tunnel_cloudflared_config" "ingress" {
  for_each   = local.plan.tunnel_id == null || length(local.backend) == 0 ? toset([]) : toset([local.plan.tunnel_id])
  account_id = var.account_id
  tunnel_id  = each.key
  depends_on = [cloudflare_zero_trust_access_application.guard]
  config = {
    ingress = concat([for role, route in local.backend : {
      hostname       = route.host
      service        = "http://traefik:8081"
      origin_request = { http_host_header = route.host }
    }], [{ service = "http_status:404" }])
  }
  lifecycle { prevent_destroy = true }
}
resource "cloudflare_dns_record" "vps" {
  for_each   = local.backend
  zone_id    = var.zone_id
  name       = each.value.host
  type       = local.plan.tunnel_id != null ? "CNAME" : (try(strcontains(var.origin_ip, ":"), false) ? "AAAA" : "A")
  content    = local.plan.tunnel_id != null ? "${local.plan.tunnel_id}.cfargotunnel.com" : var.origin_ip
  ttl        = 1
  proxied    = true
  depends_on = [cloudflare_zero_trust_access_application.guard, cloudflare_zero_trust_tunnel_cloudflared_config.ingress]
  lifecycle {
    prevent_destroy = true
    precondition {
      condition     = local.plan.tunnel_id != null || var.origin_ip != null
      error_message = "Informe origin_ip para o proxy direto ou o ID de um túnel dedicado."
    }
  }
}
resource "cloudflare_workers_script" "docs" {
  count              = local.docs ? 1 : 0
  account_id         = var.account_id
  script_name        = "${local.plan.prefix}-docs"
  main_module        = "docs.mjs"
  content_file       = "${path.module}/docs.mjs"
  content_sha256     = filesha256("${path.module}/docs.mjs")
  compatibility_date = "2025-05-01"
  bindings = [
    { name = "API_HOST", type = "plain_text", text = local.plan.hosts.api.host },
    { name = "DOCS_HOST", type = "plain_text", text = cloudflare_pages_project.site["docs"].subdomain }
  ]
}
data "cloudflare_dns_record" "docs_origin" {
  for_each      = local.plan.docs_only ? toset([local.plan.docs_record_id]) : toset([])
  zone_id       = var.zone_id
  dns_record_id = each.key
}
resource "cloudflare_workers_route" "docs" {
  for_each   = local.docs ? toset(["/doc", "/docs", "/docs/*", "/openapi.json"]) : toset([])
  zone_id    = var.zone_id
  pattern    = "${local.plan.hosts.api.host}${each.value}"
  script     = cloudflare_workers_script.docs[0].script_name
  depends_on = [cloudflare_dns_record.vps]
  lifecycle {
    precondition {
      condition     = alltrue([for record in data.cloudflare_dns_record.docs_origin : record.proxied && record.name == local.plan.hosts.api.host])
      error_message = "A documentação exige um hostname da API existente e com proxy ativo."
    }
  }
}

output "bull_board_access_aud" {
  description = "Audience da aplicação Access do painel de filas quando o host é gerenciado."
  value       = try(cloudflare_zero_trust_access_application.guard["bull_board"].aud, null)
}
