/**
 * Contact form for victoriavonberg.com.
 * The site posts an inquiry here; this emails it to the practice. Nothing is stored or logged.
 */
const TO = 'care@victoriavonberg.com';
const MAX_PER_HOUR = 30;   // safety limit against spam floods

function doPost(e) {
  try {
    const p = (e && e.parameter) || {};
    const get = (k, max) => String(p[k] || '').trim().slice(0, max);
    const line = (k, max) => get(k, max).replace(/\s+/g, ' ');

    // Hidden field people never see. Bots fill it in: pretend it worked, send nothing.
    if (get('website', 100)) return reply({ ok: true });

    const name = line('fullname', 100), email = line('email', 150), message = get('message', 3000);
    if (!name || !/^[^\s@<>",;]+@[^\s@<>",;]+\.[^\s@<>",;]+$/.test(email) || get('adult', 5) !== 'yes')
      return reply({ ok: false, error: 'invalid' });

    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    const cache = CacheService.getScriptCache(), key = 'n' + Math.floor(Date.now() / 3600000);
    const n = Number(cache.get(key) || 0);
    if (n >= MAX_PER_HOUR) return reply({ ok: false, error: 'busy' });
    cache.put(key, String(n + 1), 3700);
    lock.releaseLock();

    MailApp.sendEmail({
      to: TO,
      replyTo: email,
      name: 'Website inquiry',
      subject: 'New client inquiry',   // no name here, so it stays off phone lock screens
      body: [
        'Name: ' + name,
        'Email: ' + email,
        'Phone: ' + (line('phone', 40) || '-'),
        'Preferred format: ' + (line('format', 60) || '-'),
        'Insurance: ' + (line('insurance', 120) || '-'),
        '',
        message || '(no message)',
        '',
        '--',
        'Sent from the contact form on victoriavonberg.com. Reply to this email to write back.'
      ].join('\n')
    });
    return reply({ ok: true });
  } catch (err) {
    return reply({ ok: false, error: 'failed' });
  }
}

function reply(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
