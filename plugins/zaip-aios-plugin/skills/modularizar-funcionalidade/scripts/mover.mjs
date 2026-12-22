// Reescreve apenas referências estáticas em uma cópia local de código autorizada.
import fs from 'node:fs';
import path, { posix as p } from 'node:path';
import { createRequire } from 'node:module';

const suffixes = ['.ts', '.tsx', '.js', '.jsx'];
const code = /\.(?:ts|tsx|js|jsx)$/;

function check(ok, message) {
  if (!ok) throw new Error(message);
}

function checkedPath(name, directory) {
  const full = path.resolve(name);
  let cursor = path.parse(full).root;
  for (const part of full.slice(cursor.length).split(path.sep)) {
    cursor = path.join(cursor, part);
    const stat = fs.lstatSync(cursor);
    check(!stat.isSymbolicLink() && (cursor !== full || directory
      ? stat.isDirectory() : stat.isFile() && stat.nlink === 1), 'Link ou tipo de arquivo inválido.');
  }
  return full;
}

function safe(name) {
  check(typeof name === 'string' && name.length <= 240 && name.split('/').every(part =>
    /^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$/.test(part) && !part.endsWith('.') &&
    !/^(?:con|prn|aux|nul|com\d|lpt\d|node_modules|dist|build|coverage)(?:\.|$)/i.test(part)),
  'Caminho ambíguo ou reservado.');
}

function readText(file) {
  check(fs.statSync(file).size <= 2 ** 21, 'Arquivo maior que 2 MiB.');
  return new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(fs.readFileSync(file));
}

function sources(root) {
  const files = new Map();
  let total = 0;
  function visit(dir) {
    for (const child of fs.readdirSync(path.join(root, dir)).sort()) {
      const name = p.join(dir, child);
      safe(name);
      const file = path.join(root, name);
      const stat = fs.lstatSync(file);
      check(!stat.isSymbolicLink(), 'Link bloqueado em ' + name);
      if (stat.isDirectory()) {
        visit(name);
        continue;
      }
      check(stat.isFile() && stat.nlink === 1 && code.test(name) && !name.endsWith('.d.ts'),
        'Use um recorte só com fontes regulares TS/TSX/JS/JSX. Confira ' + name);
      total += stat.size;
      check(files.size < 1024 && total <= 32 * 2 ** 20, 'Reduza o recorte de código.');
      files.set(name, readText(file));
    }
  }
  visit('');
  return files;
}

function moves(ts, raw, files) {
  const spec = JSON.parse(raw);
  check(Object.keys(spec).join() === 'movimentos' && Array.isArray(spec.movimentos) &&
    spec.movimentos.length, 'Informe uma lista de movimentos.');
  // JSON.parse aceita a última ocorrência de uma chave repetida.
  const tree = ts.parseJsonText('mapa.json', raw);
  function unique(node) {
    if (ts.isObjectLiteralExpression(node)) {
      check(new Set(node.properties.map(prop => prop.name.text)).size === node.properties.length,
        'Chave repetida no mapa.');
    }
    ts.forEachChild(node, unique);
  }
  unique(tree);
  const result = new Map();
  const reserved = new Map();
  function reserve(name) {
    const pieces = name.split('/');
    for (let i = 1; i <= pieces.length; i++) {
      const prefix = pieces.slice(0, i).join('/');
      const key = prefix.toLowerCase();
      const folder = i < pieces.length;
      check(!reserved.has(key) || (folder && reserved.get(key) === prefix + '/'),
        'Colisão de caminhos em ' + prefix);
      reserved.set(key, folder ? prefix + '/' : prefix);
    }
  }
  for (const name of files.keys()) reserve(name);
  for (const pair of spec.movimentos) {
    check(Object.keys(pair).sort().join() === 'destino,origem', 'Movimento inválido.');
    const { origem, destino } = pair;
    safe(origem);
    safe(destino);
    check(files.has(origem) && !result.has(origem), 'Origem ausente ou repetida em ' + origem);
    check(p.extname(origem) === p.extname(destino) && !destino.endsWith('.d.ts'),
      'Preserve a extensão de ' + origem);
    reserve(destino);
    result.set(origem, destino);
  }
  return result;
}

function resolveLocal(files, from, spec) {
  const base = p.join(p.dirname(from), spec);
  const choices = code.test(spec) ? [base] :
    suffixes.flatMap(ext => [base + ext, p.join(base, 'index' + ext)]);
  if (spec.endsWith('.js')) choices.push(base.slice(0, -3) + '.ts', base.slice(0, -3) + '.tsx');
  if (spec.endsWith('.jsx')) choices.push(base.slice(0, -4) + '.tsx');
  const hits = choices.filter(file => files.has(file));
  check(hits.length === 1, 'Referência ausente ou ambígua em ' + from + ' para ' + spec);
  return hits[0];
}

function rewrite(ts, files, map) {
  const target = name => map.get(name) ?? name;
  const after = new Set([...files.keys()].map(target));
  const output = new Map();
  const imports = [];
  for (const [name, text] of files) {
    const ast = ts.createSourceFile(name, text, ts.ScriptTarget.Latest, true);
    check(!ast.parseDiagnostics.length && !ast.referencedFiles.length, 'Revise sintaxe e diretivas em ' + name);
    const changes = [];
    function visit(node) {
      check(!ts.isImportEqualsDeclaration(node) && !ts.isImportTypeNode(node) && !ts.isMetaProperty(node) &&
        !(ts.isIdentifier(node) && ['require', '__dirname', '__filename'].includes(node.text)) &&
        !(ts.isCallExpression(node) && node.expression.kind === ts.SyntaxKind.ImportKeyword),
      'Dependência não suportada em ' + name);
      if ((ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) && node.moduleSpecifier) {
        const token = node.moduleSpecifier;
        const spec = token.text;
        if (/^\.\.?\//.test(spec)) {
          check(/^[a-zA-Z0-9_.\/-]+$/.test(spec) && !spec.endsWith('/') &&
            token.getText(ast).slice(1, -1) === spec, 'Referência não suportada em ' + name);
          const old = resolveLocal(files, name, spec);
          if (old !== target(old) || name !== target(name)) {
            let next = p.relative(p.dirname(target(name)), target(old))
              .replace(code, spec.match(code)?.[0] ?? '');
            if (!next.startsWith('../')) next = './' + next;
            check(resolveLocal(after, target(name), next) === target(old), 'Destino de import incorreto.');
            if (next !== spec) {
              imports.push({ arquivo: target(name), antes: spec, depois: next });
              changes.push({ start: token.getStart(ast) + 1, end: token.end - 1, next });
            }
          } else {
            check(resolveLocal(after, name, spec) === old, 'Import alterado indiretamente.');
          }
        } else {
          check(/^(?:node:|(?:@[a-zA-Z0-9_.-]+\/)?[a-zA-Z0-9_])[a-zA-Z0-9_./-]+$/.test(spec) ||
            /^[a-zA-Z0-9_]$/.test(spec), 'Alias ou caminho não suportado em ' + name);
        }
      }
      ts.forEachChild(node, visit);
    }
    visit(ast);
    let updated = text;
    for (const { start, end, next } of changes.reverse()) {
      updated = updated.slice(0, start) + next + updated.slice(end);
    }
    output.set(target(name), updated);
  }
  return { output, imports };
}

function writeNew(folder, output) {
  const created = [];
  const dirs = new Set();
  function mkdir(dir) {
    if (dirs.has(dir)) return;
    if (dir !== folder) mkdir(path.dirname(dir));
    fs.mkdirSync(dir);
    dirs.add(dir);
    created.push([dir, fs.lstatSync(dir, { bigint: true })]);
  }
  try {
    mkdir(folder);
    for (const [name, text] of output) {
      const file = path.join(folder, name);
      mkdir(path.dirname(file));
      const fd = fs.openSync(file, 'wx');
      try {
        const stat = fs.lstatSync(file, { bigint: true });
        check(stat.isFile() && stat.ino === fs.fstatSync(fd, { bigint: true }).ino,
          'Arquivo substituído durante a criação.');
        created.push([file, stat]);
        fs.writeFileSync(fd, text);
      } finally {
        fs.closeSync(fd);
      }
    }
  } catch (error) {
    for (const [file, before] of created.reverse()) {
      try {
        const now = fs.lstatSync(file, { bigint: true });
        if (now.dev !== before.dev || now.ino !== before.ino || now.isSymbolicLink()) continue;
        if (before.isDirectory()) fs.rmdirSync(file);
        else fs.unlinkSync(file);
      } catch {
        console.error('Confira a saída parcial em ' + folder);
      }
    }
    throw error;
  }
}

function main(args) {
  check(args.length === 2 || (args.length === 4 && args[2] === '--aplicar' && args[3]),
    'Uso: mover.mjs RAIZ MAPA.json [--aplicar DESTINO]');
  const compiler = process.env.ZAIP_TYPESCRIPT;
  check(compiler && path.isAbsolute(compiler), 'Informe ZAIP_TYPESCRIPT absoluto.');
  const ts = createRequire(import.meta.url)(checkedPath(compiler, false));
  check(ts.version === '5.9.3', 'Use TypeScript 5.9.3.');
  const root = checkedPath(args[0], true);
  const files = sources(root);
  const map = moves(ts, readText(checkedPath(args[1], false)), files);
  const { output, imports } = rewrite(ts, files, map);
  if (args[3]) {
    const folder = path.resolve(args[3]);
    checkedPath(path.dirname(folder), true);
    const relative = path.relative(root, folder);
    check(relative.startsWith('..' + path.sep) || path.isAbsolute(relative),
      'Use um destino novo fora da origem.');
    writeNew(folder, output);
  }
  console.log(JSON.stringify({ modo: args[3] ? 'aplicado' : 'simulado',
    movimentos: [...map].map(([origem, destino]) => ({ origem, destino })), imports }));
}

try {
  main(process.argv.slice(2));
} catch (error) {
  console.error('Bloqueado. ' + error.message);
  process.exitCode = 1;
}
