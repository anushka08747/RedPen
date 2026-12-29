// A browser without built-in AI must never send student work to the cloud before the teacher agrees.
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

const generateContent = vi.fn(async () => ({ response: { text: () => '{}', inferenceSource: 'in_cloud' } }));
vi.mock('firebase/ai', async (orig) => ({
  ...(await orig<typeof import('firebase/ai')>()),
  getAI: () => ({}),
  getGenerativeModel: () => ({ generateContent }),
}));
vi.mock('../src/data/firebase', () => ({ getFirebaseApp: () => ({}) }));

import { NeedsConsentError, runAI } from '../src/ai/hybrid';

const schema = { type: 'object', properties: {} } as never;
beforeEach(() => generateContent.mockClear());
afterEach(() => vi.unstubAllGlobals());

test('no built-in AI, no consent: asks first and sends nothing', async () => {
  await expect(runAI({ purpose: 'transcribe', studentData: true, parts: ['x'], schema })).rejects.toBeInstanceOf(NeedsConsentError);
  expect(generateContent).not.toHaveBeenCalled();
});

test('no built-in AI, consent given: uses the cloud', async () => {
  const r = await runAI({ purpose: 'transcribe', studentData: true, cloudConsent: true, parts: ['x'], schema });
  expect(r.where).toBe('cloud');
});

test('public material still goes to the cloud', async () => {
  const r = await runAI({ purpose: 'scheme', studentData: false, parts: ['x'], schema });
  expect(r.where).toBe('cloud');
});

test('with built-in AI, the on-device call is made', async () => {
  vi.stubGlobal('LanguageModel', class {});
  generateContent.mockResolvedValueOnce({ response: { text: () => '{}', inferenceSource: 'on_device' } });
  const r = await runAI({ purpose: 'transcribe', studentData: true, parts: ['x'], schema });
  expect(r.where).toBe('device');
});
