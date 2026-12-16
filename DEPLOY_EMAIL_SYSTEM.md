# Nevisan Email Capture + WhatsApp Credit System — Deployment Guide

## 🎯 **What This Deploys**

| Component | Purpose |
|-----------|---------|
| **Frontend Popup** | Exit-intent + scroll-50% + 30s delay → email capture |
| **API `/api/capture-email`** | Generates unique `WELCOME100-XXXXXX` coupon, sends Resend email, returns WhatsApp link |
| **API `/api/resend-webhook`** | Tracks delivery/opens/clicks, forwards to wacrm |
| **wacrm Automation** | Detects coupon in WhatsApp → applies ₹100 wallet credit |
| **wacrm Templates** | 8 Meta-approved templates for full lifecycle |

---

## 📋 **Prerequisites**

| Service | Account Needed | Free Tier |
|---------|----------------|-----------|
| **Resend** | resend.com | 3,000 emails/mo |
| **wacrm** | Self-hosted (Hostinger) | $5/mo hosting |
| **Netlify/Vercel** | For API functions | Free tier |
| **Meta Business** | WhatsApp Cloud API | Free |

---

## 🚀 **Deployment Steps**

### **1. Deploy API Functions (Netlify Functions)**

```bash
# In your nevisan-website-src repo:
mkdir -p netlify/functions
cp api/capture-email.js netlify/functions/capture-email.js
cp api/resend-webhook.js netlify/functions/resend-webhook.js
```

**netlify.toml** (add to repo root):
```toml
[build]
  command = "python scripts/build_production_js.py"
  publish = "."
  functions = "netlify/functions"

[functions]
  node_bundler = "esbuild"
  external_node_modules = ["crypto"]

[[redirects]]
  from = "/api/*"
  to = "/.netlify/functions/:splat"
  status = 200

[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
```

### **2. Configure Environment Variables (Netlify Dashboard → Site Settings → Environment Variables)**

| Variable | Value | Required |
|----------|-------|----------|
| `RESEND_API_KEY` | `re_...` from Resend dashboard | ✅ |
| `FROM_EMAIL` | `brewguide@nevisan.in` (verified domain) | ✅ |
| `BASE_URL` | `https://nevisan.in` | ✅ |
| `RESEND_WEBHOOK_SECRET` | Random string (for signature verification) | Optional |

### **3. Set Up Resend**

1. **Verify domain** `nevisan.in` in Resend → Domains
2. **Create email template** "Welcome Brew Guide" with merge tags:
   - `{{coupon_code}}` → unique code
   - `{{whatsapp_link}}` → pre-filled WhatsApp URL
   - `{{brew_guide_url}}` → PDF URL
3. **Configure webhook** in Resend → Webhooks:
   - URL: `https://nevisan.in/api/resend-webhook`
   - Events: `email.delivered`, `email.opened`, `email.clicked`, `email.bounced`, `email.complained`
   - Secret: Same as `RESEND_WEBHOOK_SECRET`

### **4. Deploy wacrm (Hostinger)**

```bash
# 1. Fork wacrm
# https://github.com/ArnasDon/wacrm → Fork

# 2. Clone your fork locally
git clone https://github.com/<your-username>/wacrm.git
cd wacrm

# 3. Copy automation + templates
cp ../nevisan-website-src/wacrm/automation-welcome-coupon.json ./automations/
cp ../nevisan-website-src/wacrm/templates.json ./templates/

# 4. Install & configure
npm install
cp .env.example .env.local
# Edit .env.local with your credentials (see below)

# 5. Run migrations
npx supabase link --project-ref YOUR_SUPABASE_REF
npx supabase db push

# 5. Deploy to Hostinger
# hPanel → Websites → Create site → Web App → Import fork
# Add env vars → Deploy
```

**wacrm `.env.local` required variables:**
```bash
# Supabase
NEXT_PUBLIC_SUPABASE_URL=https://YOUR-PROJECT.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_ROLE_KEY=eyJ...

# Meta Cloud API
META_APP_ID=2017406685551099
META_APP_SECRET=dbd1c27324a3b7c53096563fd143b8f1
META_VERIFY_TOKEN=nevisan-webhook-verify-2026
WHATSAPP_PHONE_NUMBER_ID=123456789012345  # FROM META DASHBOARD
WHATSAPP_BUSINESS_ACCOUNT_ID=987654321098765  # FROM META DASHBOARD
META_PAGE_ACCESS_TOKEN=EAAcq0hjcGfsBSiJ3CXf4KfRliks8ZBNz5DTlyQN5kuH0toL4G1wpGMAgFFw8Cv7yrJY8iwk9soTDRYXB4WAa23LFGo6EC6DQnZBGpack3jVor4wrpLIeLukZAxddXTswwkC4WcNQrDYOzV8aGGO7vPFmHUYsXLpMDRwl9jVqwc4kbYbw3D92CsQyUSTPWwmgMZCoiOSkhTGHcXMtKuKX
META_USER_ACCESS_TOKEN=EAAcq0hjcGfsBStbIDbrdzwz9DJEq2zN6pvMjHEydFwg1ZAyfXVThTdDXLIaJJBxBss5MajJhiUstfWAeAcAvXjmhlP2CcDkQ4mZAW5jnARsOM2KPibXZCDiit0HW27tZCE5N6ZAZC2jMKlEBNWWLWBc3elMjocMZCC2TNVZBME1VOjxjCP9bPsZBTb4qpQfbh2QJo7EwFdocdqsaahT1H
META_PAGE_ID=1156239704231807
META_INSTAGRAM_BUSINESS_ACCOUNT_ID=17841476834424758

# Security
ENCRYPTION_KEY=$(openssl rand -base64 32)

# App
NEXT_PUBLIC_APP_URL=https://your-crm-domain.hostinger.app
NEXT_PUBLIC_APP_LOCALE=en
NEXT_PUBLIC_APP_NAME=Nevisan CRM
```

### **5. Import wacrm Automation + Templates**

In wacrm dashboard:
1. **Settings → Automations → Import** → Select `automation-welcome-coupon.json`
2. **Settings → Templates → Import** → Select `templates.json` (8 templates)
3. **Submit each template** to Meta for approval (takes 1-5 min each)

### **6. Add Email Capture to Website**

**Option A: Include in all pages (recommended)**
```html
<!-- Before </body> in index.html, product pages, journal pages -->
<script>
  // Inject email capture component
  fetch('/components/email-capture.html')
    .then(r => r.text())
    .then(html => {
      document.body.insertAdjacentHTML('beforeend', html);
    });
</script>
```

**Option B: Direct include (if not using build step)**
```html
<!-- In <head> -->
<link rel="preload" href="/components/email-capture.html" as="fetch" crossorigin>

<!-- Before </body> -->
<div id="email-capture-container"></div>
<script>
  fetch('/components/email-capture.html')
    .then(r => r.text())
    .then(html => document.getElementById('email-capture-container').innerHTML = html);
</script>
```

### **7. Create Brew Guide PDF**

Ensure `/brew-guide.pdf` exists at your domain root (or update `BREW_GUIDE_URL` in API).

---

## ✅ **Verification Checklist**

| Step | Test |
|------|------|
| 1. API deploy | `curl -X POST https://nevisan.in/api/capture-email -d '{"email":"test@example.com"}'` → returns coupon + WhatsApp link |
| 2. Resend webhook | Send test email → check Netlify function logs for `email.delivered` |
| 3. wacrm automation | Send `WELCOME100-A1B2C3` to CRM WhatsApp number → wallet credit applied |
| 4. Templates | All 8 templates show "Approved" in wacrm → Templates tab |
| 5. Frontend popup | Visit site in incognito → exit intent / scroll 50% / wait 30s → popup appears |
| 5. Email flow | Enter email in popup → receive welcome email with coupon + WhatsApp link |
| 6. WhatsApp flow | Click WhatsApp link → code pre-filled → send → receive credit confirmation |

---

## 💰 **Cost Summary**

| Service | Monthly Cost |
|---------|--------------|
| Netlify Functions | Free (125K invocations) |
| Resend | Free (3K emails) |
| Hostinger (wacrm) | ~$5/mo (Premium plan) |
| Supabase | Free (500MB) |
| **Total** | **~$5/mo** |

---

## 🔧 **Troubleshooting**

| Issue | Fix |
|-------|-----|
| Popup not showing | Check `nev_capture_dismissed` cookie; clear cookies; check console for JS errors |
| Email not sending | Verify `RESEND_API_KEY`; check Resend dashboard for API errors; verify domain |
| Coupon not detected | Check wacrm automation logs; ensure template name matches `welcome_credit_applied` |
| WhatsApp link not opening | Ensure `wa.me` link format correct; test on mobile |
| Credit not applied | Check wacrm contact wallet_balance; verify automation trigger condition |

---

## 📈 **Next Enhancements**

1. **A/B test popup copy** (different headlines, incentives)
2. **Segment welcome emails** by traffic source (UTM-based content)
3. **Add SMS fallback** for non-email capture (phone number field)
4. **Referral automation** (wacrm: detect referral code → credit both parties)
5. **Abandoned cart email** (30 min after cart created, no checkout)

---

## 📞 **Support**

- **Resend issues:** Resend dashboard → Logs
- **wacrm issues:** wacrm dashboard → Automations → Runs log
- **Netlify functions:** Netlify dashboard → Functions → Logs
- **Meta template rejection:** wacrm → Templates → View rejection reason