import Ajv from 'ajv';
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import { CallToolRequestSchema, ListToolsRequestSchema, ErrorCode, McpError } from '@modelcontextprotocol/sdk/types.js';

// Monte após o middleware de autenticação e o parser JSON com limite de tamanho.
// autenticar recebe a requisição e devolve a identidade do verificador do projeto.
export function rotaMcp(contrato, handlers, autenticar) {
  const ajv = new Ajv({ strict: true });
  const tools = new Map();
  for (const t of contrato.tools) {
    if (tools.has(t.name) || !Object.hasOwn(handlers, t.handler) ||
        typeof handlers[t.handler] !== 'function' || !Array.isArray(t.escopos) || !t.escopos.length) {
      throw new Error('Confira nomes, escopos e handlers do contrato.');
    }
    tools.set(t.name, { ...t, validar: ajv.compile(t.inputSchema) });
  }
  if (!tools.size || typeof autenticar !== 'function') throw new Error('Contrato ou verificador ausente.');

  return async (req, res) => {
    const identidade = await autenticar(req);
    if (!identidade?.sujeito || !identidade.conta || !Array.isArray(identidade.escopos)) {
      res.status(401).end();
      return;
    }
    const permitido = (t) => t.escopos.every((s) => identidade.escopos.includes(s));
    const server = new Server({ name: 'mcp-aplicacao', version: '1.0.0' }, { capabilities: { tools: {} } });
    server.setRequestHandler(ListToolsRequestSchema, async () => ({
      tools: [...tools.values()].filter(permitido).map(({ name, description, inputSchema }) =>
        ({ name, description, inputSchema })),
    }));
    server.setRequestHandler(CallToolRequestSchema, async ({ params }) => {
      const t = tools.get(params.name);
      if (!t || !permitido(t)) throw new McpError(ErrorCode.InvalidParams, 'Ferramenta indisponível.');
      const args = params.arguments ?? {};
      if (!t.validar(args)) throw new McpError(ErrorCode.InvalidParams, 'Argumentos inválidos.');
      // Cada handler aplica o vínculo da conta também na consulta ao sistema de origem.
      try {
        const resultado = await handlers[t.handler](args, identidade);
        return { content: [{ type: 'text', text: JSON.stringify(resultado) }] };
      } catch {
        return { isError: true, content: [{ type: 'text', text: 'A operação não foi concluída.' }] };
      }
    });
    const transport = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined, enableJsonResponse: true });
    res.on('close', () => { void server.close(); });
    await server.connect(transport);
    await transport.handleRequest(req, res, req.body);
  };
}
