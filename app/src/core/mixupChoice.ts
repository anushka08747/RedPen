// Helpers for mix-ups a teacher sets by hand, and for checking the model's written correction.
import { normalizeText } from './normalize';
import type { SchemePoint } from './types';

// Verbs and fillers that start most mix-up descriptions ("Identifying it as...") and say nothing about the idea.
const FILLER = new Set(
  'identifying thinking claiming calling stating confusing assuming saying believing using forgetting treating mixing that this with from only when because does have been being into than then they them their there which would should could'.split(' '),
);
const words = (s: string) => new Set(normalizeText(s).split(/[^a-z0-9]+/).filter((w) => w.length >= 4 && !FILLER.has(w)));

/**
 * Best guess at which listed mix-up an answer shows: the one whose telling words appear in the answer.
 * Words that are also in the question or the correct answer don't count. A tie or no match gives undefined.
 */
export function suggestMixup(point: Pick<SchemePoint, 'mixups' | 'text'>, answer: string, question = '', answerKey = ''): string | undefined {
  const given = words(`${point.text} ${question} ${answerKey}`);
  const said = words(answer);
  const scored = point.mixups
    .map((m) => ({ id: m.id, n: [...words(m.description)].filter((w) => said.has(w) && !given.has(w)).length }))
    .sort((a, b) => b.n - a.n);
  if (!scored.length || scored[0].n === 0 || scored[1]?.n === scored[0].n) return undefined;
  return scored[0].id;
}

/**
 * True when a "correction" only repeats what the student wrote. Exact after normalising, never fuzzy:
 * "the model is overfitting" is a real correction of "the model is underfitting".
 */
export function repeatsAnswer(correction: string, answer: string): boolean {
  const strip = (s: string) => normalizeText(s).replace(/\./g, ' ').replace(/\s+/g, ' ').trim();
  const c = strip(correction);
  return c.length > 0 && ` ${strip(answer)} `.includes(` ${c} `);
}
