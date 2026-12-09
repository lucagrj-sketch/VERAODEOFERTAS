// Importa o ofertas.json baixado do gerador (docs/gerador.html) para a fila do bot.
//   npm run importar -- caminho/para/ofertas.json
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { adicionarOfertas, lerFila } from './fila.js';

const arquivo = process.argv[2];
if (!arquivo) {
  console.error('Use: npm run importar -- caminho/para/ofertas.json');
  process.exit(1);
}
let dados;
try {
  dados = JSON.parse(readFileSync(path.resolve(process.env.INIT_CWD || process.cwd(), arquivo), 'utf8'));
} catch (e) {
  console.error(`Não consegui ler ${arquivo}: ${e.message}`);
  process.exit(1);
}
const lista = Array.isArray(dados) ? dados : [dados];
const { adicionadas, ignoradas } = adicionarOfertas(lista);
console.log(`✅ ${adicionadas.length} oferta(s) adicionada(s) à fila.`);
for (const { oferta, motivo } of ignoradas) console.log(`⚠️ Ignorada "${oferta.titulo || '(sem nome)'}": ${motivo}`);
console.log(`📦 Pendentes na fila agora: ${lerFila().filter((o) => o.status === 'pendente').length}`);
