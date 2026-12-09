// Formatador de ofertas — usado pela página do gerador (navegador) e pelo bot (Node).
// Gera o texto no formato do WhatsApp: *negrito*, _itálico_, ~riscado~.
// Funciona como <script> comum (window.Formatar) e via require() no Node.

(function (raiz) {
'use strict';

const LOJAS = {
  shopee: { nome: 'Shopee', emoji: '🧡' },
  mercadolivre: { nome: 'Mercado Livre', emoji: '💛' },
  amazon: { nome: 'Amazon', emoji: '📦' },
  magalu: { nome: 'Magalu', emoji: '💙' },
  aliexpress: { nome: 'AliExpress', emoji: '❤️' },
  outra: { nome: '', emoji: '🛍️' },
};

// Aceita "199,90", "199.90", "1.299,90", "R$ 1299" etc. Devolve número ou null.
function lerPreco(valor) {
  if (valor === null || valor === undefined) return null;
  if (typeof valor === 'number') return Number.isFinite(valor) ? valor : null;
  let s = String(valor).replace(/R\$|\s/gi, '').trim();
  if (!s) return null;
  if (s.includes(',')) {
    s = s.replace(/\./g, '').replace(',', '.');
  } else if ((s.match(/\./g) || []).length > 1) {
    s = s.replace(/\./g, '');
  }
  const n = Number(s);
  return Number.isFinite(n) && n > 0 ? n : null;
}

function formatarReais(n) {
  return n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' }).replace(/\u00a0/g, ' ');
}

function calcularDesconto(antigo, novo) {
  if (!antigo || !novo || novo >= antigo) return 0;
  return Math.round((1 - novo / antigo) * 100);
}

/**
 * oferta = {
 *   titulo, loja ('shopee' | 'mercadolivre' | 'amazon' | 'magalu' | 'aliexpress' | 'outra'),
 *   nomeLoja (quando loja = 'outra'), precoAntigo, precoNovo, cupom, frete, observacao,
 *   link, parcelamento
 * }
 */
function formatarOferta(oferta, opcoes = {}) {
  const { aviso = true } = opcoes;
  const o = oferta || {};
  const loja = LOJAS[o.loja] || LOJAS.outra;
  const nomeLoja = (o.loja === 'outra' || !LOJAS[o.loja]) ? (o.nomeLoja || '').trim() : loja.nome;
  const antigo = lerPreco(o.precoAntigo);
  const novo = lerPreco(o.precoNovo);
  const desconto = calcularDesconto(antigo, novo);

  const linhas = [];
  const titulo = (o.titulo || '').trim();
  const selo = desconto >= 40 ? '🚨' : '🔥';
  linhas.push(`${selo} *${titulo || 'Oferta'}*`);
  linhas.push('');

  if (antigo && novo && antigo > novo) linhas.push(`~De ${formatarReais(antigo)}~`);
  if (novo) {
    linhas.push(`✅ *Por ${formatarReais(novo)}*${desconto >= 5 ? ` (${desconto}% OFF)` : ''}`);
  }
  if (o.parcelamento && String(o.parcelamento).trim()) linhas.push(`💳 ${String(o.parcelamento).trim()}`);
  if (o.cupom && String(o.cupom).trim()) linhas.push(`🎟️ Cupom: *${String(o.cupom).trim().toUpperCase()}*`);
  if (o.frete) linhas.push('🚚 Frete grátis');
  if (o.observacao && String(o.observacao).trim()) linhas.push(`📝 ${String(o.observacao).trim()}`);

  linhas.push('');
  if (nomeLoja) linhas.push(`${loja.emoji} ${nomeLoja}`);
  linhas.push(`👉 ${(o.link || '').trim() || '(cole o link aqui)'}`);

  if (aviso) {
    linhas.push('');
    linhas.push('_Preço e estoque podem mudar a qualquer momento._');
  }
  return linhas.join('\n');
}

// Confere os campos mínimos. Devolve lista de problemas (vazia = ok).
function validarOferta(o) {
  const erros = [];
  if (!o || !String(o.titulo || '').trim()) erros.push('Falta o nome do produto.');
  if (!lerPreco(o && o.precoNovo)) erros.push('Falta o preço atual (ou ele está inválido).');
  const link = String((o && o.link) || '').trim();
  if (!/^https?:\/\//i.test(link)) erros.push('O link precisa começar com http:// ou https://');
  const antigo = lerPreco(o && o.precoAntigo);
  const novo = lerPreco(o && o.precoNovo);
  if (antigo && novo && novo >= antigo) erros.push('O preço "de" precisa ser maior que o preço "por".');
  return erros;
}

const api = { LOJAS, lerPreco, formatarReais, calcularDesconto, formatarOferta, validarOferta };
if (typeof module !== 'undefined' && module.exports) module.exports = api;
else raiz.Formatar = api;
})(typeof window !== 'undefined' ? window : globalThis);
