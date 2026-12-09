import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

export const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ARQUIVO = path.join(RAIZ, 'config.json');

const PADRAO = {
  grupos: [],
  fusoHorario: 'America/Sao_Paulo',
  horarios: ['09:00', '12:30', '18:30', '21:00'],
  ofertasPorHorario: 2,
  intervaloEntreOfertasSegundos: [45, 120],
  enviarImagem: true,
  avisoNoFinal: true,
};

export function lerConfig({ exigirGrupos = true } = {}) {
  let usuario = {};
  if (existsSync(ARQUIVO)) {
    try {
      usuario = JSON.parse(readFileSync(ARQUIVO, 'utf8'));
    } catch (e) {
      throw new Error(`config.json está com erro de formatação: ${e.message}`);
    }
  } else if (exigirGrupos) {
    throw new Error('Não achei o config.json. Copie o config.example.json para config.json e preencha.');
  }
  const c = { ...PADRAO, ...usuario };

  const problemas = [];
  if (exigirGrupos) {
    const validos = (c.grupos || []).filter((g) => /@g\.us$/.test(g) && !g.startsWith('COLE-'));
    if (!validos.length) problemas.push('Coloque pelo menos um ID de grupo em "grupos" (rode "npm run grupos" para descobrir).');
    c.grupos = validos;
  }
  for (const h of c.horarios) {
    if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(h)) problemas.push(`Horário inválido: "${h}" (use HH:MM, ex.: "09:00").`);
  }
  if (!Number.isInteger(c.ofertasPorHorario) || c.ofertasPorHorario < 1) problemas.push('"ofertasPorHorario" precisa ser um número inteiro maior que 0.');
  const [min, max] = c.intervaloEntreOfertasSegundos || [];
  if (!(min >= 0 && max >= min)) problemas.push('"intervaloEntreOfertasSegundos" precisa ser [mínimo, máximo], ex.: [45, 120].');
  if (problemas.length) throw new Error('Problemas no config.json:\n- ' + problemas.join('\n- '));
  return c;
}
