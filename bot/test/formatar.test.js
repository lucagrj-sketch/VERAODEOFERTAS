import { test } from 'node:test';
import assert from 'node:assert/strict';
import { formatarOferta, lerPreco, validarOferta } from '../src/formatar.js';

test('lê preços nos formatos brasileiros', () => {
  assert.equal(lerPreco('199,90'), 199.9);
  assert.equal(lerPreco('R$ 1.299,90'), 1299.9);
  assert.equal(lerPreco('139.90'), 139.9);
  assert.equal(lerPreco(''), null);
  assert.equal(lerPreco('abc'), null);
});

test('monta a mensagem com desconto, cupom e frete', () => {
  const t = formatarOferta({ titulo: 'Ventilador', loja: 'shopee', precoAntigo: '200', precoNovo: '100', cupom: 'verao10', frete: true, link: 'https://x.com/a_b' });
  assert.match(t, /~De R\$ 200,00~/);
  assert.match(t, /\*Por R\$ 100,00\* \(50% OFF\)/);
  assert.match(t, /Cupom: \*VERAO10\*/);
  assert.match(t, /Frete grátis/);
  assert.match(t, /🧡 Shopee/);
  assert.match(t, /👉 https:\/\/x\.com\/a_b/);
});

test('sem aviso quando pedido', () => {
  const t = formatarOferta({ titulo: 'X', precoNovo: '10', link: 'https://x' }, { aviso: false });
  assert.doesNotMatch(t, /podem mudar/);
});

test('valida campos obrigatórios', () => {
  assert.deepEqual(validarOferta({ titulo: 'X', precoNovo: '10', link: 'https://x' }), []);
  assert.equal(validarOferta({}).length, 3);
  assert.equal(validarOferta({ titulo: 'X', precoAntigo: '5', precoNovo: '10', link: 'https://x' }).length, 1);
});
