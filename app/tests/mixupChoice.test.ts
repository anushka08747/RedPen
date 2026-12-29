import { expect, test } from 'vitest';
import { sheetFeedbackPrompt } from '../src/ai/prompts';
import { repeatsAnswer, suggestMixup } from '../src/core/mixupChoice';
import { lostPoints } from '../src/marking/feedback';
import scheme from '../public/demo/scheme.json';
import type { SchemeQuestion } from '../src/core/types';

const all = (Array.isArray(scheme) ? scheme : (scheme as { scheme?: unknown; questions?: unknown }).scheme ?? (scheme as { questions?: unknown }).questions) as SchemeQuestion[];
const q22 = all.find((q) => q.qNo === '22')!;
const answer = 'The model is underfitting because the test accuracy is low.';
const describe22 = (id?: string) => q22.points.flatMap((p) => p.mixups).find((m) => m.id === id)?.description;

test('a hand-set mix-up is matched to the listed idea the answer shows', () => {
  expect(describe22(suggestMixup(q22.points[0], answer, q22.question, q22.answerKey))).toBe('Identifying it as underfitting');
});

test('no guess when the answer shows none of the listed ideas, or two equally', () => {
  expect(suggestMixup(q22.points[0], 'I do not know.', q22.question, q22.answerKey)).toBeUndefined();
  const p = { text: 'x', mixups: [{ id: 'a', description: 'Calling it a square' }, { id: 'b', description: 'Calling it a circle' }] };
  expect(suggestMixup(p, 'a square or a circle')).toBeUndefined();
});

test('the chosen mix-up reaches the feedback prompt', () => {
  const p = q22.points[0];
  const id = suggestMixup(p, answer, q22.question, q22.answerKey);
  const w = { qNo: '22', text: answer, results: [{ pointId: p.id, result: 'mixup' as const, mixupId: id, decidedBy: 'teacher' as const }], marks: { [p.id]: 0 } };
  const lost = lostPoints(q22, w);
  expect(lost[0].mistake).toBe('Identifying it as underfitting');
  expect(sheetFeedbackPrompt('q', 'k', answer, lost)).toContain('wrong idea: Identifying it as underfitting');
});

test('a correction copied from the answer is caught, a real one is not', () => {
  expect(repeatsAnswer('The model is underfitting because the test accuracy is low.', answer)).toBe(true);
  expect(repeatsAnswer('the model is underfitting', answer)).toBe(true);
  expect(repeatsAnswer('The model is overfitting', answer)).toBe(false);
  expect(repeatsAnswer('The model is overfitting because the test accuracy is low.', answer)).toBe(false);
  expect(repeatsAnswer('', answer)).toBe(false);
});
