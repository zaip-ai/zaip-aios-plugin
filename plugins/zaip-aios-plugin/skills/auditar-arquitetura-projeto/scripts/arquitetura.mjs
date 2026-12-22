#!/usr/bin/env node
/**
 * node arquitetura.mjs RAIZ [--isolado]
 * Parser confiável TypeScript 5.9.3 ao lado do script ou ZAIP_TYPESCRIPT absoluto.
 * Saída JSON {arquivos, dependencias, achados:[{regra,arquivo,linha,nivel,...}]}.
 * 0 sem erros, 1 violação, 2 uso ou ferramenta inválida. Somente leitura.
 * Inspeciona sintaxe e caminhos. Não substitui o build, o teste isolado ou a
 * revisão de serviços, imports indiretos, efeitos de execução e dados privados.
 */
import fs from 'node:fs'
import path, { posix as p } from 'node:path'
import { createRequire, isBuiltin } from 'node:module'
import { fileURLToPath } from 'node:url'

const [dir, flag, ...extra] = process.argv.slice(2)
const isolated = flag === '--isolado'
const report = { arquivos: 0, dependencias: Object.create(null), achados: [] }
const files = new Set()
const edges = new Map()
const configs = new Map()
const manifests = new Map()
const workspaces = new Map()
const extensions = ['.ts', '.tsx', '.mts', '.cts', '.js', '.jsx', '.mjs', '.cjs', '.d.ts']
const ignored = new Set(['.local', '.agents', '.codex', 'dist', 'build',
  'coverage', '.next', '.turbo', '.astro', '.vite', '.cache', '__pycache__', '.venv'])
let root, ts

function finding(regra, arquivo, linha = 1, details = {}, nivel = 'erro') {
  report.achados.push({ regra, arquivo, linha, nivel, ...details })
}

function uncertain(rule, file, line) {
  finding(rule, file, line, {}, isolated ? 'erro' : 'aviso')
}

function parser() {
  const target = process.env.ZAIP_TYPESCRIPT ??
    fileURLToPath(new URL('./node_modules/typescript/lib/typescript.js', import.meta.url))
  if (!path.isAbsolute(target)) throw Error()
  const trusted = fs.realpathSync(target)
  const relative = path.relative(root, trusted)
  if (isolated && !relative.startsWith('..' + path.sep) && !path.isAbsolute(relative)) throw Error()
  const compiler = createRequire(import.meta.url)(trusted)
  if (compiler.version !== '5.9.3') throw Error()
  return compiler
}

// O resolvedor só consulta nomes inventariados. Não usa o carregador do projeto,
// plugins do compilador, scripts de pacote ou leituras sinalizadas por imports.
const source = /\.[cm]?[jt]sx?$/i
function collect(folder = '.', excluded = false) {
  for (const ent of fs.readdirSync(path.join(root, folder), { withFileTypes: true })) {
    const name = p.join(folder, ent.name)
    if (ent.isSymbolicLink()) finding('link', name)
    else if (ent.isFile()) {
      if (excluded || /\.(?:generated|gen|min)\.[cm]?[jt]sx?$/i.test(name)) {
        if (isolated && source.test(name)) finding('fonte-excluida', name)
      } else files.add(name)
    } else if (ent.isDirectory()) {
      if (ent.name === '.git') continue
      if (ent.name === 'node_modules') {
        if (isolated) finding('dependencias-instaladas', name)
        continue
      }
      const skip = excluded || ignored.has(ent.name)
      if (!skip || isolated) collect(name, skip)
    }
  }
}

function read(name) {
  if (fs.statSync(path.join(root, name)).size > 2 * 1024 * 1024) {
    finding('arquivo-grande', name)
    return ''
  }
  return fs.readFileSync(path.join(root, name), 'utf8').replace(/^\uFEFF/, '')
}

function nearest(map, name) {
  let dir = p.dirname(name)
  for (;;) {
    if (map.has(dir)) return map.get(dir)
    if (dir === '.') return
    dir = p.dirname(dir)
  }
}

function loadManifests() {
  for (const name of files) {
    const dir = p.dirname(name)
    if (p.basename(name) === 'tsconfig.json') configs.set(dir, name)
    if (p.basename(name) !== 'package.json') continue
    try {
      const pkg = JSON.parse(read(name))
      const deps = { ...pkg.devDependencies, ...pkg.peerDependencies, ...pkg.optionalDependencies, ...pkg.dependencies }
      manifests.set(dir, deps)
      if (pkg.name) workspaces.set(pkg.name, dir)
      if (isolated && Object.values(deps).some(v => /^(?:file|link|workspace|portal):|^(?:\.\.?\/|\/|[a-z]:)/i.test(v))) {
        finding('dependencia-privada', name)
      }
    } catch {
      finding('manifesto-invalido', name)
    }
  }
}

const options = new Map()
function config(name, seen = new Set()) {
  if (!name) return {}
  if (options.has(name)) return options.get(name)
  if (seen.has(name) || !files.has(name)) return {}
  seen.add(name)
  const { config: cfg, error } = ts.parseConfigFileTextToJson(name, read(name))
  if (error || !cfg) {
    finding('tsconfig-invalido', name)
    return {}
  }
  const dir = p.dirname(name)
  let inherited = {}
  for (const base of [cfg.extends ?? []].flat()) {
    const from = typeof base === 'string' && base.startsWith('.') ? p.join(dir, base) : ''
    const target = [from, from + '.json', from + '/tsconfig.json'].find(f => files.has(f))
    if (target && !seen.has(target)) inherited = { ...inherited, ...config(target, new Set(seen)) }
    else uncertain('tsconfig-nao-resolvido', name, 1)
  }
  const opts = cfg.compilerOptions ?? {}
  const result = { ...inherited }
  if (typeof opts.baseUrl === 'string') result.base = p.join(dir, opts.baseUrl)
  if (opts.paths) {
    result.aliases = Object.entries(opts.paths).map(([key, targets]) => {
      const [start, end] = key.split('*')
      const valid = Array.isArray(targets) && targets.every(v => typeof v === 'string')
      if (!valid) finding('alias-invalido', name)
      return { start, end, targets: valid ? targets : [], base: result.base ?? dir }
    }).sort((a, b) => Number(a.end !== undefined) - Number(b.end !== undefined) || b.start.length - a.start.length)
  }
  options.set(name, result)
  return result
}

function resolvePath(target) {
  const name = p.normalize(target)
  if (files.has(name)) return name
  const stem = name.replace(/\.[cm]?jsx?$/, '')
  for (const ext of extensions) if (files.has(stem + ext)) return stem + ext
  for (const ext of extensions) {
    const index = p.join(name, 'index' + ext)
    if (files.has(index)) return index
  }
}

function resolveImport(spec, file, line, opts) {
  if (/^(?:[a-z]:|\/)|\\|^file:/i.test(spec)) {
    finding('caminho-externo', file, line)
    return
  }
  let paths = []
  if (spec.startsWith('.')) paths.push(p.join(p.dirname(file), spec))
  else {
    for (const { start, end, targets, base } of opts.aliases ?? []) {
      if (end === undefined ? spec !== start : !spec.startsWith(start) || !spec.endsWith(end)) continue
      const middle = spec.slice(start.length, spec.length - (end?.length ?? 0))
      paths = targets.map(t => p.join(base, t.replace('*', () => middle)))
      break
    }
    if (!paths.length && opts.base) {
      const local = resolvePath(p.join(opts.base, spec))
      if (local) return local
    }
    if (!paths.length) {
      const pkg = spec.split('/').slice(0, spec.startsWith('@') ? 2 : 1).join('/')
      if (workspaces.has(pkg)) paths.push(p.join(workspaces.get(pkg), spec.slice(pkg.length)))
      else if (isBuiltin(spec)) return
      else if (/^(?:@?(?:private|internal|interno)[/-]|#)|^@[^/]+\/(?:private|internal|interno|core)(?:\/|$)/i.test(spec)) {
        uncertain('dependencia-privada', file, line)
        return
      } else {
        if (isolated && !Object.hasOwn(nearest(manifests, file) ?? {}, pkg)) {
          finding('pacote-nao-declarado', file, line)
        }
        return
      }
    }
  }
  for (const candidate of paths) {
    const local = resolvePath(candidate)
    if (local) return local
  }
  uncertain('import-nao-resolvido', file, line)
}

function boundary(file, target, line) {
  const [layer, owner] = file.split('/')
  const [dest, other, ...rest] = target.split('/')
  const layers = ['apps', 'modules', 'packages']
  if (layers.includes(dest) && layers.indexOf(layer) > layers.indexOf(dest)) {
    finding('direcao', file, line, { destino: target })
  }
  if (layer === 'apps' && dest === 'apps' && owner !== other) {
    finding('apps-cruzados', file, line, { destino: target })
  }
  const isTest = /(?:^|\/)(?:testing|__tests__|tests?)\/|\.(?:spec|test)\./.test(file)
  if (/(?:^|\/)testing\//.test(target)) {
    if (!isTest) finding('simulador-em-producao', file, line, { destino: target })
    return
  }
  if (layer === 'apps' && dest === 'modules' && /^(frontend|backend)\/index\.[cm]?[jt]sx?$/.test(rest.join('/'))) return
  if (dest === 'modules' && !(layer === dest && owner === other) &&
      !/^(?:src\/)?(?:index\.[cm]?[jt]sx?$|contracts(?:\/|\.[cm]?[jt]sx?$))/.test(rest.join('/'))) {
    finding('modulo-privado', file, line, { destino: target })
  }
}

function inspect(file) {
  if (isolated && /^(?:(?:modules|services)\/)?core\/(?!(?:contracts|testing)\/)/i.test(file)) {
    finding('core-no-recorte', file)
  }
  const text = read(file)
  const count = text ? text.split(/\r\n?|\n/).length - Number(/[\n\r]$/.test(text)) : 0
  if (count > 400) finding('linhas', file, count > 800 ? 801 : 401, { total: count }, count > 800 ? 'erro' : 'aviso')
  const src = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true)
  const lineOf = node => src.getLineAndCharacterOfPosition(node.getStart(src)).line + 1
  if (src.parseDiagnostics.length) {
    finding('sintaxe', file, src.getLineAndCharacterOfPosition(src.parseDiagnostics[0].start ?? 0).line + 1)
  }
  const opts = config(nearest(configs, file))
  const deps = new Map()
  const domain = /(?:^|\/)(?:domain|dominio)\//i.test(file)
  const query = /(?:^|[./_-])(?:queries|query|consultas?)(?:[./_-]|$)/i.test(file)
  const write = /(?:^|[./_-])(?:commands?|writes?|publishers?|comandos?|escrita)(?:[./_-]|$)|WritePort|CommandBus/i
  const infra = /(?:^|[./_-])(?:adapters?|infra(?:structure)?|controllers?|http|persistence|application|routes?|database|frontend|backend)(?:[./_-]|$)/i

  function add(arg, node) {
    const line = lineOf(node)
    if (!arg || !ts.isStringLiteralLike(arg)) {
      uncertain('import-dinamico', file, line)
      return
    }
    const spec = arg.text
    if (isolated && /^(?:(?:node:)?(?:https?|http2|net|tls|dgram|dns|child_process|worker_threads|cluster|undici)(?:\/|$)|https?:\/\/)/i.test(spec)) {
      finding('rede-ou-processo', file, line)
    }
    const local = resolveImport(spec, file, line, opts)
    if (local) {
      if (!deps.has(local)) deps.set(local, line)
      boundary(file, local, line)
    }
    if (domain && (infra.test(local ?? spec) || isBuiltin(spec) ||
        /^(?:hono|express|kysely|pg|redis|bullmq|@supabase|@prisma)(?:\/|$)/.test(spec))) {
      finding('dominio', file, line)
    }
    if (query && (write.test(local ?? spec) || (ts.isImportDeclaration(node) && write.test(node.importClause?.getText(src) ?? '')))) {
      finding('cqrs-porta-escrita', file, line)
    }
  }

  function visit(node) {
    if (ts.isImportDeclaration(node) || (ts.isExportDeclaration(node) && node.moduleSpecifier)) add(node.moduleSpecifier, node)
    else if (ts.isImportTypeNode(node)) add(node.argument.literal, node)
    else if (ts.isExternalModuleReference(node)) add(node.expression, node)
    else if (ts.isCallExpression(node) || ts.isNewExpression(node)) {
      const callee = node.expression
      const name = ts.isIdentifier(callee) ? callee.text : callee.name?.text
      const arg = node.arguments?.[0]
      if (callee.kind === ts.SyntaxKind.ImportKeyword || name === 'require') add(arg, node)
      if (isolated && (/^(WebSocket|XMLHttpRequest|EventSource|Worker)$/.test(name) ||
          (name === 'fetch' && (!arg || !ts.isStringLiteralLike(arg) || !/^\/(?!\/)/.test(arg.text))))) {
        finding('rede-ou-processo', file, lineOf(node))
      }
      if (domain && name === 'fetch') finding('dominio', file, lineOf(node))
      if (query && /^(?:insert(?:Into)?|update(?:Table)?|delete(?:From)?|upsert|save|publish|dispatch|emit|write|persist)$/i.test(name)) {
        finding('cqrs-efeito', file, lineOf(node))
      }
    }
    ts.forEachChild(node, visit)
  }
  visit(src)
  report.dependencias[file] = [...deps.keys()].sort()
  edges.set(file, deps)
  report.arquivos++
}

// Propaga o alcance de cada superfície pelos índices e demais intermediários.
function surfaces() {
  const reverse = new Map()
  for (const [file, imports] of edges) for (const target of imports.keys()) {
    if (!reverse.has(target)) reverse.set(target, [])
    reverse.get(target).push(file)
  }
  const surface = file => /^(?:modules\/[^/]+\/(?:src\/)?|apps\/)(frontend|backend)\//.exec(file)?.[1]
  for (const side of ['frontend', 'backend']) {
    const reaches = new Map()
    for (const file of edges.keys()) if (surface(file) === side) reaches.set(file, file)
    for (const [file, endpoint] of reaches) {
      for (const parent of reverse.get(file) ?? []) {
        if (reaches.has(parent)) continue
        if (surface(parent)) {
          if (!parent.startsWith('apps/') || !endpoint.startsWith('apps/')) {
            finding('superficies-cruzadas', parent, edges.get(parent).get(file), { destino: endpoint })
          }
        } else reaches.set(parent, endpoint)
      }
    }
  }
}

function cycles() {
  const seen = new Set()
  const active = new Set()
  function visit(file) {
    seen.add(file)
    active.add(file)
    for (const [target, line] of edges.get(file)) {
      if (active.has(target)) finding('ciclo', file, line, { destino: target })
      else if (edges.has(target) && !seen.has(target)) visit(target)
    }
    active.delete(file)
  }
  for (const file of edges.keys()) if (!seen.has(file)) visit(file)
}

let code = 0
try {
  if (!dir || extra.length || (flag && !isolated)) throw Error()
  root = fs.realpathSync(dir)
  ts = parser()
  collect()
  loadManifests()
  for (const file of [...files].sort()) {
    if (source.test(file)) inspect(file)
  }
  surfaces()
  cycles()
  if (report.arquivos === 0) uncertain('sem-fontes', '.', 1)
  if (report.achados.some(a => a.nivel === 'erro')) code = 1
} catch {
  finding('ferramenta', '.')
  console.error('Confira a raiz, permissões de leitura, argumentos e ZAIP_TYPESCRIPT (5.9.3).')
  code = 2
}
console.log(JSON.stringify(report))
process.exitCode = code
