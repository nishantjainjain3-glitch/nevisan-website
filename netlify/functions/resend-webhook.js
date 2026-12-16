/**
 * Resend Webhook Handler
 * POST /api/resend-webhook
 * 
 * Receives: delivery, bounce, complaint, open, click events
 * Logs to console + can forward to wacrm via API
 */

const crypto = require('crypto');

const RESEND_WEBHOOK_SECRET = process.env.RESEND_WEBHOOK_SECRET || '';
const SIGNATURE_TOLERANCE_SECONDS = 5 * 60;

function headerValue(headers, name) {
  const wanted = name.toLowerCase();
  for (const key of Object.keys(headers || {})) {
    if (key.toLowerCase() === wanted) return headers[key];
  }
  return undefined;
}

// Resend signs webhooks the Svix way: HMAC-SHA256 over "{id}.{timestamp}.{body}"
// keyed with the base64 part of the whsec_ secret. "svix-signature" carries one
// or more space-separated "v1,<base64>" values (multiple during key rotation).
function verifyResendSignature(event) {
  if (!RESEND_WEBHOOK_SECRET) return { ok: false, reason: 'missing_secret' };

  const id = headerValue(event.headers, 'svix-id');
  const timestamp = headerValue(event.headers, 'svix-timestamp');
  const signature = headerValue(event.headers, 'svix-signature');
  if (!id || !timestamp || !signature) return { ok: false, reason: 'missing_signature_headers' };

  const now = Math.floor(Date.now() / 1000);
  if (!/^\d+$/.test(timestamp) || Math.abs(now - Number(timestamp)) > SIGNATURE_TOLERANCE_SECONDS) {
    return { ok: false, reason: 'timestamp_out_of_tolerance' };
  }

  const key = Buffer.from(RESEND_WEBHOOK_SECRET.replace(/^whsec_/, ''), 'base64');
  const expected = crypto
    .createHmac('sha256', key)
    .update(`${id}.${timestamp}.${event.body || ''}`)
    .digest('base64');

  const provided = signature
    .split(' ')
    .map(part => part.trim())
    .filter(Boolean)
    .map(part => (part.startsWith('v1,') ? part.slice(3) : part));

  const match = provided.some(sig => {
    const a = Buffer.from(sig);
    const b = Buffer.from(expected);
    return a.length === b.length && crypto.timingSafeEqual(a, b);
  });

  return match ? { ok: true } : { ok: false, reason: 'signature_mismatch' };
}

exports.handler = async function(event, context) {
  const headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type, svix-id, svix-timestamp, svix-signature',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Content-Type': 'application/json'
  };

  if (event.httpMethod === 'OPTIONS') {
    return { statusCode: 200, headers, body: '' };
  }

  if (event.httpMethod !== 'POST') {
    return { statusCode: 405, headers, body: JSON.stringify({ error: 'Method not allowed' }) };
  }

  // Verify the Resend (Svix) signature before trusting the payload.
  const verification = verifyResendSignature(event);
  if (!verification.ok) {
    console.warn(`[Resend Webhook] Rejected: ${verification.reason}`);
    return { statusCode: 401, headers, body: JSON.stringify({ error: 'Invalid signature' }) };
  }

  try {
    const payload = JSON.parse(event.body);
    const { type, data, created_at } = payload;

    // Log event
    console.log(`[Resend Webhook] ${type}`, {
      email: data?.email,
      email_id: data?.email_id,
      tags: data?.tags,
      created_at
    });

    // Handle specific event types
    switch (type) {
      case 'email.delivered':
        // Email reached inbox
        await handleDelivered(data);
        break;
      case 'email.opened':
        // Recipient opened email
        await handleOpened(data);
        break;
      case 'email.clicked':
        // Recipient clicked a link
        await handleClicked(data);
        break;
      case 'email.bounced':
        // Email bounced (hard/soft)
        await handleBounced(data);
        break;
      case 'email.complained':
        // Recipient marked as spam
        await handleComplained(data);
        break;
      default:
        console.log(`Unhandled event type: ${type}`);
    }

    return { statusCode: 200, headers, body: JSON.stringify({ received: true }) };

  } catch (err) {
    console.error('Webhook error:', err);
    return { statusCode: 500, headers, body: JSON.stringify({ error: err.message }) };
  }
};

async function handleDelivered(data) {
  // TODO: Update contact status in wacrm / DB
  // Example: await wacrm.contacts.update(data.email, { email_status: 'delivered', last_delivered: new Date() });
  console.log('📬 Delivered:', data.email);
}

async function handleOpened(data) {
  // Track engagement
  console.log('👁️ Opened:', data.email);
  // Could trigger: if opened but not clicked WhatsApp link after 24h → send reminder
}

async function handleClicked(data) {
  const { url, email } = data;
  console.log('🖱️ Clicked:', email, url);
  
  // Track which link was clicked
  if (url?.includes('wa.me')) {
    console.log('✅ WhatsApp link clicked by:', email);
    // Could trigger: wacrm contact tag 'whatsapp_link_clicked'
  } else if (url?.includes('brew-guide.pdf')) {
    console.log('📄 Brew guide downloaded by:', email);
  }
}

async function handleBounced(data) {
  const { email, bounce_type, bounce_classification } = data;
  console.log('📮 Bounced:', email, bounce_type, bounce_classification);
  
  // Hard bounce = invalid email, suppress future sends
  if (bounce_classification === 'hard' || bounce_type === 'permanent') {
    console.log('🚫 Hard bounce - suppressing:', email);
    // TODO: Add to suppression list in Resend + wacrm
  }
}

async function handleComplained(data) {
  const { email } = data;
  console.log('🚨 Spam complaint:', email);
  // TODO: Add to suppression list immediately
}