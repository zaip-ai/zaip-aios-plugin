import { changeTool, fields, label, readTool, required } from "./io.mjs";

const leadId = { type: "integer", minimum: 1, maximum: Number.MAX_SAFE_INTEGER };
function account(env) {
  return required(env, "KOMMO_SUBDOMAIN", /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/);
}
function request(ctx, path, method = "GET", body) {
  const token = required(ctx.env, "KOMMO_ACCESS_TOKEN");
  return ctx.request("https://" + account(ctx.env) + ".kommo.com/api/v4/" + path, {
    method, headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
}
async function lead({ id }, ctx) {
  const data = await request(ctx, "leads/" + id);
  if (data?.id !== id || typeof data.name !== "string") throw new Error("Lead inesperado.");
  return { id, name: data.name, pipeline_id: data.pipeline_id, status_id: data.status_id };
}
export const tools = {
  consultar_conta_kommo: readTool("Consulta a conta Kommo selecionada no .env.", fields(), async (_, ctx) => {
    const data = await request(ctx, "account");
    if (!Number.isSafeInteger(data?.id) || typeof data.name !== "string") throw new Error("Conta inesperada.");
    return { id: data.id, name: data.name };
  }),
  consultar_lead_kommo: readTool("Consulta um lead por ID, com funil e etapa.", fields({ id: leadId }), lead),
  renomear_lead_kommo: changeTool("Revisa e confirma a alteração de nome de um lead.", fields({ id: leadId, nome: label }), {
    async snapshot(args, ctx) {
      const data = await lead(args, ctx);
      return { conta: account(ctx.env), lead: data.id, campo: "name", atual: data.name, proposto: args.nome };
    },
    write: ({ id, nome }, ctx) => request(ctx, "leads/" + id, "PATCH", { name: nome })
  })
};
