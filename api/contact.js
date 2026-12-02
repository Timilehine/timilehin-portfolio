// Vercel Function: POST /api/contact
// Emails each contact-form submission via Resend. Nothing is stored.
// Env (server-side only): RESEND_API_KEY, CONTACT_TO_EMAIL, CONTACT_FROM_EMAIL.
import { contactEmail } from '../lib/email/contactEmail.js';

const LIMIT = 5;
const WINDOW_MS = 60_000;
const hits = new Map(); // ip -> timestamps (best-effort; resets on cold start)
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

function isRateLimited(ip) {
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter((t) => now - t < WINDOW_MS);
  recent.push(now);
  hits.set(ip, recent);
  if (hits.size > 2000) for (const [k, v] of hits) if (now - v[v.length - 1] > WINDOW_MS) hits.delete(k);
  return recent.length > LIMIT;
}

const str = (v, max = 5000) => (typeof v === 'string' ? v.trim().slice(0, max) : '');

export async function POST(request) {
  try {
    const ip = (request.headers.get('x-forwarded-for') || '').split(',')[0].trim() || 'unknown';
    if (isRateLimited(ip)) {
      return json({ ok: false, error: 'Too many messages. Please try again in a minute.' }, 429);
    }

    let data;
    try {
      data = await request.json();
    } catch {
      return json({ ok: false, error: 'Invalid request.' }, 400);
    }
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      return json({ ok: false, error: 'Invalid request.' }, 400);
    }

    // Honeypot: bots fill hidden fields; pretend success and send nothing.
    if (str(data.company)) return json({ ok: true });

    const name = str(data.name, 120);
    const email = str(data.email, 200);
    const message = str(data.message, 5000);
    const topic = str(data.topic, 200);
    const details = [
      { label: 'Budget', value: str(data.budget, 80) },
      { label: 'Timeline', value: str(data.timeline, 80) },
      { label: 'Company', value: str(data.organisation, 160) },
    ];

    const errors = {};
    if (name.length < 2) errors.name = 'Please enter your name.';
    if (!EMAIL_RE.test(email)) errors.email = 'Please enter a valid email address.';
    if (message.length < 10) errors.message = 'Please write at least 10 characters.';
    if (Object.keys(errors).length) return json({ ok: false, errors }, 422);

    const { subject, html, text } = contactEmail({ name, email, message, topic, details });
    const from = process.env.CONTACT_FROM_EMAIL || 'Website <onboarding@resend.dev>';
    const to = process.env.CONTACT_TO_EMAIL;
    const apiKey = process.env.RESEND_API_KEY;

    if (!apiKey) {
      console.info('[contact] Preview mode (RESEND_API_KEY not set). Would send:', { from, to: to || '(CONTACT_TO_EMAIL not set)', replyTo: email, subject, text });
      return json({ ok: true, preview: true });
    }
    if (!to) {
      console.error('[contact] CONTACT_TO_EMAIL is not set');
      return json({ ok: false, error: 'Could not send right now. Please email directly.' }, 502);
    }

    const { Resend } = await import('resend');
    const resend = new Resend(apiKey);
    const { error } = await resend.emails.send({ from, to, replyTo: email, subject, html, text });
    if (error) {
      console.error('[contact] Resend error:', error);
      return json({ ok: false, error: 'Could not send right now. Please email directly.' }, 502);
    }
    return json({ ok: true });
  } catch (err) {
    console.error('[contact] Unexpected error:', err);
    return json({ ok: false, error: 'Something went wrong. Please email directly.' }, 500);
  }
}
