import { cp, mkdir, copyFile } from 'node:fs/promises';
await mkdir('dist/docs/vendor', { recursive: true });
await cp('docs', 'dist/docs', { recursive: true });
await copyFile('openapi.json', 'dist/openapi.json');
for (const [source, target] of [['swagger-ui.css','swagger-ui.css'], ['swagger-ui-bundle.js','swagger-ui-bundle.js'], ['LICENSE','LICENSE']]) {
  await copyFile('node_modules/swagger-ui-dist/' + source, 'dist/docs/vendor/' + target);
}
