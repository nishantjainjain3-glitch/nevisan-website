/**
 * Nevisan Email Capture API
 * POST /api/capture-email
 * Body: { email, source, utm_source, utm_medium, utm_campaign, page_url, referrer }
 * Returns: { success, brew_guide_url }
 * 
 * Deploys to: Netlify Functions / Vercel / any Node runtime
 */


// Persistent store: Supabase table `website_signups` (service-role access only).
// Falls back to an in-memory store ONLY when Supabase env vars are missing (local dev).
const SUPABASE_URL = (process.env.SUPABASE_URL || '').replace(/\/+$/, '');
const SUPABASE_SERVICE_ROLE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY || '';
const SUPABASE_TABLE = 'website_signups';

const memorySignups = new Map(); // email -> signup record (dev fallback only)

function isSupabaseConfigured() {
  return Boolean(SUPABASE_URL && SUPABASE_SERVICE_ROLE_KEY);
}

function supabaseHeaders(extra = {}) {
  return {
    'apikey': SUPABASE_SERVICE_ROLE_KEY,
    'Authorization': `Bearer ${SUPABASE_SERVICE_ROLE_KEY}`,
    'Content-Type': 'application/json',
    ...extra
  };
}

// Returns the existing signup row for an email, or null.
async function findSignupByEmail(email) {
  const url = `${SUPABASE_URL}/rest/v1/${SUPABASE_TABLE}?email=eq.${encodeURIComponent(email)}&select=id,email_sent&limit=1`;
  const res = await fetch(url, { headers: supabaseHeaders() });
  if (!res.ok) throw new Error(`Supabase select failed: ${res.status} ${await res.text()}`);
  const rows = await res.json();
  return rows[0] || null;
}

// Inserts a signup row. Returns { row } or { conflict: true } when the email already exists.
async function insertSignup(record) {
  const res = await fetch(`${SUPABASE_URL}/rest/v1/${SUPABASE_TABLE}`, {
    method: 'POST',
    headers: supabaseHeaders({ 'Prefer': 'return=representation' }),
    body: JSON.stringify(record)
  });
  if (res.status === 409) return { conflict: true };
  if (!res.ok) throw new Error(`Supabase insert failed: ${res.status} ${await res.text()}`);
  const rows = await res.json();
  return { row: rows[0] };
}

async function updateSignup(id, patch) {
  const url = `${SUPABASE_URL}/rest/v1/${SUPABASE_TABLE}?id=eq.${encodeURIComponent(id)}`;
  const res = await fetch(url, {
    method: 'PATCH',
    headers: supabaseHeaders({ 'Prefer': 'return=minimal' }),
    body: JSON.stringify(patch)
  });
  if (!res.ok) throw new Error(`Supabase update failed: ${res.status} ${await res.text()}`);
}

// Resend configuration
const RESEND_API_KEY = process.env.RESEND_API_KEY;
const FROM_EMAIL = process.env.FROM_EMAIL || 'brewguide@nevisan.in';
const BASE_URL = process.env.BASE_URL || 'https://nevisan.in';
const BREW_GUIDE_URL = `${BASE_URL}/brew-guide.pdf`; // Must exist

// Send welcome email via Resend
async function sendWelcomeEmail(email) {
  if (!RESEND_API_KEY) {
    console.warn('RESEND_API_KEY not set - skipping email send');
    return { id: 'mock-' + Date.now() };
  }

  const html = `
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;font-family:'Plus Jakarta Sans',system-ui,sans-serif;background:#F8F6F2;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;margin:0 auto;padding:40px 20px;">
    <tr>
      <td style="background:#FFFFFF;border-radius:16px;overflow:hidden;border:1px solid #E2DDD5;">
        <tr>
          <td style="background:#15271B;padding:32px;text-align:center;">
            <img src="${BASE_URL}/brand-mark-96.webp" width="48" height="48" alt="Nevisan" style="display:block;margin:0 auto 16px;">
            <h1 style="margin:0;font-family:'Playfair Display',Georgia,serif;font-size:28px;font-weight:600;color:#FFFFFF;line-height:1.3;">
              Welcome to Nevisan
            </h1>
          </td>
        </tr>
        <tr>
          <td style="padding:32px;">
            <p style="font-size:16px;line-height:1.7;color:#1F2E24;margin:0 0 24px;">
              Thanks for joining us. Your free <strong>Brew Guide PDF</strong> is ready: it covers temperature, time, leaf ratios, cold brew and iced tea variations for all 10 teas.
            </p>
            <p style="text-align:center;margin:24px 0;">
              <a href="${BREW_GUIDE_URL}" style="display:inline-block;background:#15271B;color:#FFFFFF;padding:14px 28px;border-radius:99px;font-weight:700;font-size:15px;text-decoration:none;">Download Brew Guide PDF</a>
            </p>
            <p style="font-size:14px;line-height:1.6;color:#5C7064;margin:0;">
              You are receiving this because you asked for the brew guide at nevisan.in. To stop these emails, reply with "stop".
              <a href="${BASE_URL}/privacy-policy.html" style="color:#8A6D2F;text-decoration:underline;">Privacy policy</a>
            </p>
          </td>
        </tr>
        <tr>
          <td style="background:#F3EFE9;padding:24px;text-align:center;border-top:1px solid #E2DDD5;">
            <p style="margin:0 0 8px;font-size:13px;color:#5C7064;">Whole-leaf Assam tea. A ritual of your own.</p>
            <p style="margin:0;font-size:12px;color:#8A9A92;">Packed &amp; marketed by Mahabir Enterprise, Guwahati, Assam</p>
            <div style="margin-top:16px;">
              <a href="https://wa.me/919864245687" style="color:#8A6D2F;text-decoration:none;margin:0 8px;">WhatsApp</a>
              <a href="https://instagram.com/nevisan.tea" style="color:#8A6D2F;text-decoration:none;margin:0 8px;">Instagram</a>
              <a href="${BASE_URL}/contact.html" style="color:#8A6D2F;text-decoration:none;margin:0 8px;">Contact</a>
            </div>
          </td>
        </tr>
      </table>
    </body>
  </html>`;

  const response = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${RESEND_API_KEY}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      from: `Nevisan Tea <${FROM_EMAIL}>`,
      to: [email],
      subject: 'Your Nevisan Brew Guide',
      html,
      tags: [
        { name: 'source', value: 'website_popup' }
      ]
    })
  });

  if (!response.ok) {
    const err = await response.text();
    throw new Error(`Resend error: ${response.status} ${err}`);
  }

  return response.json();
}

// Main handler
exports.handler = async function(event, context) {
  // CORS
  const headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Content-Type': 'application/json'
  };

  if (event.httpMethod === 'OPTIONS') {
    return { statusCode: 200, headers, body: '' };
  }

  if (event.httpMethod !== 'POST') {
    return { statusCode: 405, headers, body: JSON.stringify({ error: 'Method not allowed' }) };
  }

  try {
    const body = JSON.parse(event.body || '{}');
    const { 
      email, 
      source = 'website_popup',
      utm_source = 'direct',
      utm_medium = 'organic',
      utm_campaign = 'email_capture',
      page_url = '',
      referrer = ''
    } = body;

    // Validate email (trim first so pasted addresses with spaces still work)
    const trimmedEmail = typeof email === 'string' ? email.trim() : '';
    if (!trimmedEmail || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      return { statusCode: 400, headers, body: JSON.stringify({ error: 'Valid email required' }) };
    }

    const normalizedEmail = trimmedEmail.toLowerCase();


    const persistent = isSupabaseConfigured();
    if (!persistent) {
      console.warn('Supabase env vars not set - falling back to in-memory store (data will not persist)');
    }

    // Check if already captured
    const existing = persistent
      ? await findSignupByEmail(normalizedEmail)
      : memorySignups.get(normalizedEmail) || null;

    if (existing) {
      return {
        statusCode: 200,
        headers,
        body: JSON.stringify({
          success: true,
          brew_guide_url: BREW_GUIDE_URL,
          message: 'Already subscribed'
        })
      };
    }

    // Create a new signup. Retry on concurrent duplicate signup for the same email.
    let signup = null;
    let created = false;
    for (let attempt = 0; attempt < 6 && !signup; attempt++) {
      const record = {
        email: normalizedEmail,
        source,
        utm_source,
        utm_medium,
        utm_campaign,
        page_url,
        referrer
      };

      if (persistent) {
        const result = await insertSignup(record);
        if (result.row) {
          signup = result.row;
          created = true;
        } else if (result.conflict) {
          signup = await findSignupByEmail(normalizedEmail);
        }
      } else {
        signup = { id: 'local-' + Date.now(), ...record, email_sent: false };
        memorySignups.set(normalizedEmail, signup);
        created = true;
      }
    }

    if (!signup) {
      throw new Error('Failed to create signup');
    }


    // Only a newly created signup sends the welcome email; concurrent duplicate
    // requests just return success.
    if (created) {
      // Send welcome email and wait for it: a fire-and-forget promise gets
      // frozen when the Lambda returns, so Resend is often never called.
      let emailSent = false;
      let resendEmailId = null;
      let emailError = null;
      try {
        const sent = await sendWelcomeEmail(normalizedEmail);
        if (sent && sent.id && !String(sent.id).startsWith('mock-')) {
          emailSent = true;
          resendEmailId = sent.id;
        } else {
          emailError = 'RESEND_API_KEY not set';
        }
        console.log('Welcome email sent:', sent && sent.id);
      } catch (err) {
        // Signup still succeeds even if the email fails; log for debugging.
        emailError = err && err.message ? err.message : String(err);
        console.error('Email send failed:', err);
      }

      if (persistent && signup.id) {
        try {
          await updateSignup(signup.id, {
            email_sent: emailSent,
            resend_email_id: resendEmailId,
            email_error: emailError,
            updated_at: new Date().toISOString()
          });
        } catch (err) {
          console.error('Failed to record email status:', err);
        }
      }
    }

    return {
      statusCode: 200,
      headers,
      body: JSON.stringify({
        success: true,
        brew_guide_url: BREW_GUIDE_URL
      })
    };

  } catch (err) {
    console.error('Capture error:', err);
    return {
      statusCode: 500,
      headers,
      body: JSON.stringify({ error: 'Internal server error', message: err.message })
    };
  }
};