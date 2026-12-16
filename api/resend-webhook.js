/**
 * Resend Webhook Handler
 * POST /api/resend-webhook
 * 
 * Receives: delivery, bounce, complaint, open, click events
 * Logs to console + can forward to wacrm via API
 */

const crypto = require('crypto');

// In production: verify Resend signature
// const RESEND_WEBHOOK_SECRET = process.env.RESEND_WEBHOOK_SECRET;

exports.handler = async function(event, context) {
  const headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type, Resend-Signature',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Content-Type': 'application/json'
  };

  if (event.httpMethod === 'OPTIONS') {
    return { statusCode: 200, headers, body: '' };
  }

  if (event.httpMethod !== 'POST') {
    return { statusCode: 405, headers, body: JSON.stringify({ error: 'Method not allowed' }) };
  }

  // Verify Resend signature (optional but recommended)
  // const signature = event.headers['resend-signature'] || event.headers['Resend-Signature'];
  // if (RESEND_WEBHOOK_SECRET && signature) {
  //   const expected = crypto
  //     .createHmac('sha256', RESEND_WEBHOOK_SECRET)
  //     .update(event.body)
  //     .digest('hex');
  //   if (signature !== `sha256=${expected}`) {
  //     return { statusCode: 401, headers, body: JSON.stringify({ error: 'Invalid signature' }) };
  //   }
  // }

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