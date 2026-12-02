// Builds the contact-form notification email: { subject, html, text }.
// Email-client-safe HTML: table layout, inline styles, system fonts, no external assets.

const TIMEZONE = 'Africa/Lagos';
const C = { page: '#F2F2EC', card: '#FFFFFF', ink: '#0A0A0A', muted: '#5F5F59', line: '#DCDCD4', lime: '#CDF45B', limeText: '#5B7A00' };
const FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif";

export function escapeHtml(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/**
 * @param {{ name: string, email: string, message: string, topic?: string,
 *           details?: { label: string, value: string }[], receivedAt?: Date }} input
 */
export function contactEmail({ name, email, message, topic = '', details = [], receivedAt = new Date() }) {
  const firstName = name.split(/\s+/)[0] || name;
  const subject = `${topic ? `[${topic}] ` : ''}New message from ${name}: website`;
  const when = new Intl.DateTimeFormat('en-GB', {
    timeZone: TIMEZONE, weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short',
  }).format(receivedAt);
  const preheader = message.replace(/\s+/g, ' ').slice(0, 110);
  const replyHref = `mailto:${encodeURIComponent(email)}?subject=${encodeURIComponent('Re: your message on my website')}`;
  const rows = [
    ['From', `${escapeHtml(name)}`],
    ['Email', `<a href="mailto:${escapeHtml(email)}" style="color:${C.ink};text-decoration:underline">${escapeHtml(email)}</a>`],
    ...(topic ? [['Topic', escapeHtml(topic)]] : []),
    ...details.filter((d) => d.value).map((d) => [escapeHtml(d.label), escapeHtml(d.value)]),
    ['Received', escapeHtml(when)],
  ];
  const rowHtml = rows.map(([k, v]) => `
              <tr>
                <td style="padding:8px 0;border-bottom:1px solid ${C.line};font:600 12px/1.4 ${FONT};color:${C.muted};text-transform:uppercase;letter-spacing:.06em;width:110px;vertical-align:top">${k}</td>
                <td style="padding:8px 0;border-bottom:1px solid ${C.line};font:400 15px/1.5 ${FONT};color:${C.ink};vertical-align:top">${v}</td>
              </tr>`).join('');

  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light only">
<meta name="supported-color-schemes" content="light only">
<title>${escapeHtml(subject)}</title>
</head>
<body style="margin:0;padding:0;background:${C.page}">
  <div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent;mso-hide:all">${escapeHtml(preheader)}</div>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:${C.page}">
    <tr>
      <td align="center" style="padding:32px 16px">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;background:${C.card};border-radius:16px;overflow:hidden">
          <tr>
            <td style="background:${C.ink};padding:22px 28px">
              <span style="font:700 16px/1.2 ${FONT};color:#F4F4F0">Timilehin Olaitan</span>
              <span style="font:600 12px/1.2 ${FONT};color:${C.lime};padding-left:10px;text-transform:uppercase;letter-spacing:.08em">New website message</span>
            </td>
          </tr>
          <tr>
            <td style="padding:28px 28px 8px">
              <h1 style="margin:0 0 18px;font:700 22px/1.3 ${FONT};color:${C.ink}">${escapeHtml(firstName)} sent you a message</h1>
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">${rowHtml}
              </table>
            </td>
          </tr>
          <tr>
            <td style="padding:20px 28px 8px">
              <div style="font:600 12px/1.4 ${FONT};color:${C.muted};text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px">Message</div>
              <div style="font:400 15px/1.65 ${FONT};color:${C.ink};background:${C.page};border-radius:12px;padding:16px 18px;white-space:pre-wrap">${escapeHtml(message).replace(/\r?\n/g, '<br>')}</div>
            </td>
          </tr>
          <tr>
            <td style="padding:24px 28px 32px">
              <table role="presentation" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td style="border-radius:999px;background:${C.lime}">
                    <a href="${escapeHtml(replyHref)}" style="display:inline-block;padding:14px 28px;font:700 15px/1 ${FONT};color:${C.ink};text-decoration:none;border-radius:999px">Reply to ${escapeHtml(firstName)}</a>
                  </td>
                </tr>
              </table>
              <p style="margin:16px 0 0;font:400 13px/1.5 ${FONT};color:${C.muted}">Or just hit Reply: this email's reply-to is ${escapeHtml(email)}.</p>
            </td>
          </tr>
        </table>
        <p style="margin:16px 0 0;font:400 12px/1.5 ${FONT};color:${C.muted}">Sent from the contact form on your portfolio site.</p>
      </td>
    </tr>
  </table>
</body>
</html>`;

  const text = [
    `New message from ${name}${topic ? ` (${topic})` : ''}`,
    '',
    `From: ${name}`,
    `Email: ${email}`,
    ...(topic ? [`Topic: ${topic}`] : []),
    ...details.filter((d) => d.value).map((d) => `${d.label}: ${d.value}`),
    `Received: ${when}`,
    '',
    'Message:',
    message,
    '',
    `Reply to ${firstName}: ${email}`,
  ].join('\n');

  return { subject, html, text };
}
