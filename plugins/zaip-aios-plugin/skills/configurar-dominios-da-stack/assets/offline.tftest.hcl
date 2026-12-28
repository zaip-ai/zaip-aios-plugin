mock_provider "cloudflare" {
  mock_data "cloudflare_dns_record" {
    defaults = { name = "__API_HOST__", proxied = true }
  }
}

run "single_vps" {
  command = plan
  variables {
    account_id      = "00000000000000000000000000000000"
    zone_id         = "11111111111111111111111111111111"
    origin_ip       = "192.0.2.10"
    operator_emails = ["tester@example.invalid"]
  }
  assert {
    condition     = !contains(keys(cloudflare_dns_record.vps), "admin") && !contains(keys(cloudflare_dns_record.vps), "ai-core")
    error_message = "Admin reservado e Core privado nÃƒÂ£o recebem registros."
  }
  assert {
    condition     = alltrue([for k in ["api", "webhook", "mcp", "plugin"] : local.plan.hosts[k].origin == "vps"])
    error_message = "As rotas pÃƒÂºblicas da API pertencem ÃƒÂ  origem."
  }
  assert {
    condition     = alltrue([for k, r in local.hosts : contains(keys(cloudflare_zero_trust_access_application.guard), k) if r.access == "operator"])
    error_message = "DNS de painel ou beta exige proteÃƒÂ§ÃƒÂ£o de entrada."
  }
  assert {
    condition = local.plan.hosts.bull_board.manage ? (
      cloudflare_dns_record.vps["bull_board"].proxied &&
      cloudflare_zero_trust_access_application.guard["bull_board"].domain == local.plan.hosts.bull_board.host &&
      length(cloudflare_zero_trust_access_application.guard["bull_board"].policies) == 1 &&
      cloudflare_zero_trust_access_policy.operators[0].decision == "allow"
      ) : (
      !contains(keys(cloudflare_dns_record.vps), "bull_board") &&
      !contains(keys(cloudflare_zero_trust_access_application.guard), "bull_board")
    )
    error_message = "A publicação de filas exige Access no hostname inteiro e DNS com proxy."
  }
  assert {
    condition = alltrue([for t in values(cloudflare_zero_trust_tunnel_cloudflared_config.ingress) :
      length([for r in t.config.ingress : r if r.hostname == local.plan.hosts.bull_board.host &&
        r.service == "http://traefik:8081" && try(r.origin_request.http_host_header, null) == r.hostname
      ]) == (local.plan.hosts.bull_board.manage ? 1 : 0)
    ])
    error_message = "A rota do túnel deve usar somente o hostname gerenciado de filas e encaminhá-lo intacto."
  }
  assert {
    condition = !local.plan.hosts.bull_board.manage ? true : (
      cloudflare_dns_record.vps["bull_board"].name == local.plan.hosts.bull_board.host &&
      (local.plan.tunnel_id != null ?
        cloudflare_dns_record.vps["bull_board"].type == "CNAME" && cloudflare_dns_record.vps["bull_board"].content == "${local.plan.tunnel_id}.cfargotunnel.com" :
      cloudflare_dns_record.vps["bull_board"].content == var.origin_ip)
    )
    error_message = "O registro de filas deve encaminhar o proxy ao túnel ou ao IP escolhido."
  }
}
