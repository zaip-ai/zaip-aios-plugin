import { changeTool, fields, id, pageSize, readTool, required } from "./io.mjs";

function account(env) { return required(env, "META_AD_ACCOUNT_ID", /^[1-9][0-9]{0,19}$/); }
function request(ctx, path, query, change) {
  const version = required(ctx.env, "META_GRAPH_VERSION", /^v[1-9][0-9]*\.0$/);
  const url = new URL("https://graph.facebook.com/" + version + "/" + path);
  url.search = new URLSearchParams(query).toString();
  return ctx.request(url, {
    method: change ? "POST" : "GET", headers: { Authorization: "Bearer " + required(ctx.env, "META_ACCESS_TOKEN") },
    body: change && new URLSearchParams(change)
  });
}
const cursor = { type: "string", maxLength: 2048, minLength: 1 };
export const tools = {
  listar_campanhas_meta: readTool("Lista uma página de campanhas da conta selecionada.", fields({ limite: pageSize, cursor }, []),
    async ({ limite = 25, cursor }, ctx) => {
      const data = await request(ctx, "act_" + account(ctx.env) + "/campaigns",
        { fields: "id,name,status", limit: limite, ...(cursor && { after: cursor }) });
      if (!Array.isArray(data?.data)) throw new Error("Lista inesperada.");
      return { campanhas: data.data.map(({ id, name, status }) => ({ id, name, status })),
        cursor: data.paging?.next ? data.paging.cursors?.after ?? null : null };
    }),
  pausar_campanha_meta: changeTool("Pausa a veiculação de uma campanha após revisão.", fields({ campanha: id }), {
    async snapshot({ campanha }, ctx) {
      const conta = account(ctx.env);
      const data = await request(ctx, campanha, { fields: "id,account_id,status" });
      if (data?.id !== campanha || data.account_id !== conta || !["ACTIVE", "PAUSED"].includes(data.status))
        throw new Error("Confira a conta e o estado da campanha.");
      return { conta, campanha, campo: "status", atual: data.status, proposto: "PAUSED" };
    },
    write: ({ campanha }, ctx) => request(ctx, campanha, {}, { status: "PAUSED" })
  })
};
