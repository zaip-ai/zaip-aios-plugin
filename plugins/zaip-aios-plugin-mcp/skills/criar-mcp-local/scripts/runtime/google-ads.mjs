import { changeTool, fields, id, label, pageSize, readTool, required } from "./io.mjs";

const customerPattern = /^[0-9]{10}$/;
function account(env) { return required(env, "GOOGLE_ADS_CUSTOMER_ID", customerPattern); }

async function request(ctx, operation, body) {
  const env = ctx.env;
  // Cache only for this tool invocation, including its authenticated readback.
  if (!ctx.googleToken || ctx.googleToken.until <= Date.now()) {
    const oauth = await ctx.request("https://oauth2.googleapis.com/token", {
      method: "POST", body: new URLSearchParams({
        grant_type: "refresh_token", refresh_token: required(env, "GOOGLE_ADS_REFRESH_TOKEN"),
        client_id: required(env, "GOOGLE_ADS_CLIENT_ID"), client_secret: required(env, "GOOGLE_ADS_CLIENT_SECRET")
      })
    });
    if (typeof oauth?.access_token !== "string" || !oauth.access_token) throw new Error("Renovação OAuth pendente.");
    ctx.googleToken = { value: oauth.access_token, until: Date.now() + (Math.max(0, Number(oauth.expires_in) || 0) - 60) * 1000 };
  }
  const headers = { Authorization: "Bearer " + ctx.googleToken.value, "developer-token": required(env, "GOOGLE_ADS_DEVELOPER_TOKEN"),
    "Content-Type": "application/json" };
  if (env.GOOGLE_ADS_LOGIN_CUSTOMER_ID) headers["login-customer-id"] = required(env, "GOOGLE_ADS_LOGIN_CUSTOMER_ID", customerPattern);
  const version = required(env, "GOOGLE_ADS_API_VERSION", /^v[1-9][0-9]*$/);
  return ctx.request("https://googleads.googleapis.com/" + version + "/customers/" + account(env) + "/" + operation,
    { method: "POST", headers, body: JSON.stringify(body) });
}
const select = "SELECT campaign.id, campaign.name, campaign.status FROM campaign";
function mutate({ campanha, nome }, ctx, validateOnly) {
  const resourceName = "customers/" + account(ctx.env) + "/campaigns/" + campanha;
  return request(ctx, "campaigns:mutate", { validateOnly, operations: [{ update: { resourceName, name: nome }, updateMask: "name" }] });
}
export const tools = {
  listar_campanhas_google: readTool("Lista campanhas por ID crescente. Use o cursor para a próxima página.",
    fields({ limite: pageSize, cursor: id }, []), async ({ limite = 25, cursor }, ctx) => {
      const filter = cursor ? " WHERE campaign.id > " + cursor : "";
      const data = await request(ctx, "googleAds:search", { query: select + filter + " ORDER BY campaign.id ASC LIMIT " + (limite + 1) });
      const rows = data.results ?? [];
      return { campanhas: rows.slice(0, limite).map(({ campaign: { id, name, status } }) => ({ id, name, status })),
        cursor: rows.length > limite ? rows[limite - 1].campaign.id : null };
    }),
  renomear_campanha_google: changeTool("Simula a troca de nome no Google Ads e solicita confirmação para aplicar.",
    fields({ campanha: id, nome: label }), {
      async snapshot({ campanha, nome }, ctx) {
        const data = await request(ctx, "googleAds:search", { query: select + " WHERE campaign.id = " + campanha });
        const row = data?.results?.[0]?.campaign;
        if (row?.id !== campanha || typeof row.name !== "string") throw new Error("Campanha ausente na conta selecionada.");
        return { conta: account(ctx.env), campanha, campo: "name", atual: row.name, proposto: nome };
      },
      simulate: (args, ctx) => mutate(args, ctx, true),
      write: (args, ctx) => mutate(args, ctx, false)
    })
};
