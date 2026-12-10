
run "board_requires_operators" {
  command = plan
  variables {
    account_id      = "00000000000000000000000000000000"
    zone_id         = "11111111111111111111111111111111"
    origin_ip       = "192.0.2.10"
    operator_emails = []
  }
  expect_failures = [cloudflare_zero_trust_access_policy.operators[0]]
}
