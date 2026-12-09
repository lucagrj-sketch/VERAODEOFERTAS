import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const pasta = mkdtempSync(path.join(tmpdir(), 'verao-'));
process.env.VERAO_DADOS = pasta;
const { adicionarOfertas, proximasPendentes, atualizarOferta, lerFila } = await import('../src/fila.js');

test('adiciona, ignora inválidas e duplicadas, e marca postadas', () => {
  const base = { titulo: 'A', precoNovo: '10', link: 'https://a' };
  const r = adicionarOfertas([base, { ...base }, { titulo: 'sem link', precoNovo: '5' }, { titulo: 'B', precoNovo: '20', link: 'https://b' }]);
  assert.equal(r.adicionadas.length, 2);
  assert.equal(r.ignoradas.length, 2);

  const [primeira] = proximasPendentes(1);
  assert.equal(primeira.titulo, 'A');
  atualizarOferta(primeira.id, { status: 'postada' });
  assert.equal(proximasPendentes(5).length, 1);
  assert.equal(lerFila().length, 2);
  rmSync(pasta, { recursive: true, force: true });
});
