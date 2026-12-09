// Fila de ofertas guardada em dados/fila.json
import { readFileSync, writeFileSync, renameSync, existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { randomBytes } from 'node:crypto';
import { RAIZ } from './config.js';
import { validarOferta } from './formatar.js';

const PASTA = process.env.VERAO_DADOS || path.join(RAIZ, 'dados');
export const ARQUIVO_FILA = path.join(PASTA, 'fila.json');

const CAMPOS = ['titulo', 'loja', 'nomeLoja', 'precoAntigo', 'precoNovo', 'cupom', 'parcelamento', 'frete', 'observacao', 'link', 'imagem'];

export function lerFila() {
  if (!existsSync(ARQUIVO_FILA)) return [];
  const dados = JSON.parse(readFileSync(ARQUIVO_FILA, 'utf8'));
  if (!Array.isArray(dados)) throw new Error(`${ARQUIVO_FILA} deveria conter uma lista de ofertas.`);
  return dados;
}

export function salvarFila(fila) {
  mkdirSync(PASTA, { recursive: true });
  const temp = ARQUIVO_FILA + '.tmp';
  writeFileSync(temp, JSON.stringify(fila, null, 2) + '\n');
  renameSync(temp, ARQUIVO_FILA); // grava inteiro ou nada
}

function limpar(o) {
  const r = {};
  for (const k of CAMPOS) if (o[k] !== undefined && o[k] !== '') r[k] = typeof o[k] === 'string' ? o[k].trim() : o[k];
  r.frete = !!o.frete;
  return r;
}

// Adiciona ofertas. Devolve { adicionadas, ignoradas: [{ oferta, motivo }] }
export function adicionarOfertas(novas) {
  const fila = lerFila();
  const pendentes = new Set(fila.filter((o) => o.status === 'pendente').map((o) => o.link));
  const resultado = { adicionadas: [], ignoradas: [] };
  for (const bruta of novas) {
    const o = limpar(bruta || {});
    const erros = validarOferta(o);
    if (erros.length) { resultado.ignoradas.push({ oferta: o, motivo: erros.join(' ') }); continue; }
    if (pendentes.has(o.link)) { resultado.ignoradas.push({ oferta: o, motivo: 'Esse link já está na fila.' }); continue; }
    pendentes.add(o.link);
    const item = { id: randomBytes(4).toString('hex'), status: 'pendente', criadaEm: new Date().toISOString(), ...o };
    fila.push(item);
    resultado.adicionadas.push(item);
  }
  salvarFila(fila);
  return resultado;
}

export function proximasPendentes(qtd) {
  return lerFila().filter((o) => o.status === 'pendente').slice(0, qtd);
}

export function atualizarOferta(id, mudancas) {
  const fila = lerFila();
  const o = fila.find((x) => x.id === id);
  if (!o) return;
  Object.assign(o, mudancas);
  salvarFila(fila);
}
