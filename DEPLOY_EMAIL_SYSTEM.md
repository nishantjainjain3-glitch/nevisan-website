# Nevisan Email Capture + WhatsApp Credit System — Deployment Guide

## 🎯 **What Runs Where**

| Component | Host | Purpose |
|-----------|------|---------|
| **Website** | GitHub Pages (`nevisan.in`) | Static site + email capture popup |
| **Email functions** | Netlify `nevisantea` (`https://nevisantea.netlify.app/.netlify/functions/...`) | `capture-email` generates `WELCOME100-XXXXXX` and sends via Resend; `resend-webhook` verifies Svix signatures and tracks delivery |
| **wacrm CRM** | Netlify `nevisan-crm` (`https://nevisan-crm.netlify.app`) | WhatsApp inbox, templates, automations, broadcasts |
| **wacrm database** | Supabase project `kwadnexmmcrojykxgmpu` | Auth, contacts, conversations, automations, templates |
| **Automation cron** | Netlify scheduled function in `nevisan-crm` (`netlify/functions/automation-cron.mjs`) | Calls `GET /api/automations/cron` every 5 minutes with `x-cron-secret` |

---

## 📋 **Prerequisites**

| Service | Account Needed |
|---------|----------------|
| **Resend** | Verified `nevisan.in` domain, send-only API key, webhook signing secret |
| **Netlify** | Two sites: `nevisantea` (email functions) and `nevisan-crm` (wacrm, Git-linked to `nishantjainjain3-glitch/nevisan-crm`) |
| **Supabase** | Project `kwadnexmmcrojykxgmpu`, all 68 wacrm migrations applied |
| **Meta Business** | WhatsApp Cloud API app `Nevisan AI` (app ID `2017406685551099`), WABA `1679817039780261`, phone number ID configured in wacrm |

---

## 🚀 **Deployment Steps**

### **1. Email Capture Functions (`nevisantea`)**

Functions live in the website repo under `netlify/functions/`:

- `capture-email.js` — validates email, creates `WELCOME100-XXXXXX` coupon (persisted in Supabase `website_signups`), sends Resend email, returns the `wa.me` WhatsApp link pre-filled with the code. Repeat signups for the same email return the existing coupon code.
- `resend-webhook.js` — verifies Resend/Svix signatures (HMAC-SHA256, 5-minute tolerance).

The popup posts to:

```
https://nevisantea.netlify.app/.netlify/functions/capture-email
```

Resend webhook endpoint:

```
https://nevisantea.netlify.app/.netlify/functions/resend-webhook
```

Events: `email.delivered`, `email.opened`, `email.clicked`, `email.bounced`, `email.complained`.

**Environment variables (Netlify `nevisantea`):**

| Variable | Notes |
|----------|-------|
| `RESEND_API_KEY` | Send-only Resend key (`re_...`) |
| `FROM_EMAIL` | `brewguide@nevisan.in` |
| `BASE_URL` | `https://nevisan.in` |
| `RESEND_WEBHOOK_SECRET` | Svix signing secret (`whsec_...`) |
| `SUPABASE_URL` | `https://kwadnexmmcrojykxgmpu.supabase.co` (Nevisan CRM project) |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase secret/service key — server-side only, never exposed to the browser |

**Persistent coupon/email store:** the Supabase table `public.website_signups` (RLS enabled, no public policies; only the service-role key can read/write). Columns: `email` (unique, lowercased), `coupon_code` (unique), `source`, UTM fields, `page_url`, `referrer`, `email_sent`, `resend_email_id`, `email_error`, `created_at`, `updated_at`. The function uses Supabase PostgREST with the service-role key and falls back to an in-memory Map only when those env vars are missing (local dev).

```sql
create table public.website_signups (
  id uuid primary key default gen_random_uuid(),
  email text not null unique,
  coupon_code text not null unique,
  source text not null default 'website_popup',
  utm_source text, utm_medium text, utm_campaign text,
  page_url text, referrer text,
  email_sent boolean not null default false,
  resend_email_id text, email_error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.website_signups enable row level security;
```

### **2. Resend Setup**

1. Verify domain `nevisan.in` in Resend → Domains.
2. Create the "Welcome Brew Guide" email with merge fields for coupon code, pre-filled WhatsApp link, and `https://nevisan.in/brew-guide.pdf`.
3. Add the webhook endpoint above with the signing secret.

### **3. Deploy wacrm (`nevisan-crm`)**

The production source is the public repo `nishantjainjain3-glitch/nevisan-crm` (branch `main`), which is a deploy snapshot of wacrm 0.8.0.

```bash
git clone https://github.com/nishantjainjain3-glitch/nevisan-crm.git
cd nevisan-crm
npm install
npm run build
```

The repo includes `netlify.toml` (`@netlify/plugin-nextjs`, functions directory `netlify/functions`) and the scheduled function `netlify/functions/automation-cron.mjs`.

**Environment variables (Netlify `nevisan-crm`, production):**

| Variable | Notes |
|----------|-------|
| `NEXT_PUBLIC_SUPABASE_URL` | `https://kwadnexmmcrojykxgmpu.supabase.co` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase publishable/anon key |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase secret key (server-only) |
| `ENCRYPTION_KEY` | 64-char hex key used to AES-256-GCM encrypt the WhatsApp config |
| `AUTOMATION_CRON_SECRET` | Shared secret checked by `/api/automations/cron` |
| `META_APP_ID` / `META_APP_SECRET` | Meta app credentials |
| `META_API_VERSION` | `v25.0` |
| `NEXT_PUBLIC_SITE_URL` | `https://nevisan-crm.netlify.app` |
| `NEXT_PUBLIC_APP_LOCALE` | `en` |
| `NODE_VERSION` | `22` |

**WhatsApp connection is NOT configured with env vars.** Store it through the wacrm API (owner session required):

```http
POST /api/whatsapp/config
{
  "phone_number_id": "...",
  "waba_id": "1679817039780261",
  "access_token": "EAAG...",
  "verify_token": "nevisan-webhook-verify-2026",
  "register": false
}
```

The route validates credentials against Meta, attempts `subscribed_apps`, and stores the config encrypted in `whatsapp_config`. Check with `GET /api/whatsapp/config` — expect `connected: true` and `waba_subscription.subscribed: true`.

Meta webhook callback URL:

```
https://nevisan-crm.netlify.app/api/whatsapp/webhook
```

Verify token: `nevisan-webhook-verify-2026`. Subscribe the app to the WABA with fields `messages`, `message_template_status_update`, `message_template_quality_update`, `message_template_components_update`.

**Deploy:**

```bash
npx netlify-cli@latest deploy --prod
```

### **4. Templates**

Templates are submitted directly to Meta Graph API (`POST /{waba_id}/message_templates`, language `en_IN`) using the payloads in `wacrm/templates.json`, then synced into wacrm:

```http
POST /api/whatsapp/templates/sync
```

Current state (8 Nevisan templates — all APPROVED):

| Template | Category | Status | Meta ID |
|----------|----------|--------|---------|
| `welcome_credit_applied` | MARKETING | APPROVED | `1875814490231766` |
| `reorder_nudge` | MARKETING | APPROVED | `1189420403433292` |
| `cross_sell` | MARKETING | APPROVED | `1152119767525237` |
| `winback_30` | MARKETING | APPROVED | `2272402667009606` |
| `referral_invite` | MARKETING | APPROVED | `4686915138263045` |
| `festival_offer` | MARKETING | APPROVED | `1844245603497680` |
| `subscription_renewal` | UTILITY | APPROVED | `1631031171632417` |
| `brew_guide` | UTILITY | APPROVED | `2393023738189287` |

`brew_guide` was the last one to clear review. It carries a static `Download Guide` URL button pointing at `https://nevisan.in/brew-guide.pdf`, so the PDF button reaches the recipient even though the automation engine only fills body variables.

Meta constraints discovered while submitting: text headers cannot contain emojis/formatting; quick-reply buttons cannot contain emojis or variables; body variables cannot be leading/trailing or too dense for the body length; URL buttons must be static.

`wacrm/templates.json` is the exact submitted payload plus live status and Meta template IDs. Do not use the old emoji-heavy drafts.

### **5. Tags, Custom Fields & Automations**

Tags and custom fields were seeded directly in Supabase (wacrm has no API routes for them); see `wacrm/tags-fields.json`.

Automations are created with `POST /api/automations` using the wacrm `BuilderStepInput` schema and activation validation; see the live snapshot in `wacrm/automations.json` (and the valid single-automation payload `wacrm/automation-welcome-coupon.json`).

Live automations (13):

1. **Welcome Menu** — `keyword_match` greeting words (`hi`, `hello`, `hey`, `namaste`, `menu`, `start`, `good morning`, `good evening`, whole-word) → tags `whatsapp-lead` → sends interactive 3-button menu (Blue Flower / GABA Oolong / Build 3-Pack).
2. **New Lead Tagger** — `first_inbound_message` → silently tags `whatsapp-lead` (no reply). Keeps first-time product/coupon messages from getting a second, redundant menu reply.
3. **Blue Flower Inquiry** — keyword `blue flower` → tags `interest-blue-flower`, saves `tea_preference`, replies with product link.
4. **GABA Oolong Inquiry** — keyword `gaba oolong` / `gaba` → tags `interest-gaba-oolong`, saves preference, replies with product link.
5. **3-Pack Builder** — keywords `3-pack`, `3 pack`, `build a 3-pack`… → tags `interest-3pack`, explains ₹1,399 3-pack.
6. **Surprise Me** — keyword `surprise` → tags `interest-surprise`, curated recommendation.
7. **Welcome Credit Code** — keyword `WELCOME100-` → tags `welcome-credit`, stores the message containing the code in `welcome_code`, sends approved `welcome_credit_applied` template.
8. **Shop the Collection** — keyword `shop now` / `shop the collection` → sends collection link.
9. **Reorder Due Outreach** — `tag_added: reorder-due` → sends approved `cross_sell` template, tags `reorder-outreach-sent`.
10. **Winback Outreach** — `tag_added: winback` → sends approved `cross_sell` template, tags `winback-outreach-sent`.
11. **Talk to a Human** — keywords `human`, `agent`, `customer care`, `support` (whole-word) → tags `needs-human`, assigns the conversation to the owner, acknowledges.
12. **Brew Help** — keywords `brew`, `brewing`, `steep`, `steeping`, `brew guide`, `cold brew`, `iced tea` (whole-word) → replies with the quick brew method (85–90°C, 2–2.5g, 1.5–2 min, re-steep), cold-brew/iced-tea notes, and the `brew-guide.pdf` link.
13. **Brew Guide (Post-Order)** — `tag_added: order-placed` → sends the approved `brew_guide` template (PDF button included) and tags `brew-guide-sent` so the guide is never sent twice per contact.

Two supporting tags were added for the brew flow: `order-placed` (team applies it when an order is confirmed) and `brew-guide-sent` (written by the automation itself). The brew flow is deliberately split: the keyword path answers pre-purchase questions in-session, while the template path handles the post-purchase send outside the 24-hour window.

> Engine notes: `send_template` fills body variables from `step_config.variables` (`"1"`, `"2"`, …). Templates with variable **headers** (`reorder_nudge`, `winback_30`) should not be used from a `send_template` step until header-text parameters are supported in the automation sender. Button taps on quick replies arrive as `keyword_match` too, so avoid defining both `keyword_match` and `interactive_reply` triggers for the same phrase. Trigger design: `first_inbound_message` now only runs the silent lead tagger, while all customer-facing replies use disjoint `keyword_match` triggers (greetings vs product/coupon words), so a first message gets one relevant reply.

### **6. Automation Cron**

`netlify/functions/automation-cron.mjs` runs every 5 minutes and calls:

```
GET https://nevisan-crm.netlify.app/api/automations/cron
x-cron-secret: $AUTOMATION_CRON_SECRET
```

This drains `automation_pending_executions` for `wait` / `wait_for_reply` steps. It does not schedule `time_based` automations — those still need an external dispatcher if ever created.

Verified live 2026-12-16: a test automation with a 1-minute `wait` triggered at 14:46 UTC was drained on the 14:50 UTC scheduled tick and its follow-up `add_tag` step executed.

### **7. Add Email Capture to Website**

The popup is injected on site pages and posts to the `capture-email` function URL above.

---

## ✅ **Verification Checklist**

| Step | Test |
|------|------|
| 1. Email API | `curl -X POST https://nevisantea.netlify.app/.netlify/functions/capture-email -H "Content-Type: application/json" -d '{"email":"test@example.com"}'` → returns coupon + WhatsApp link |
| 2. Resend webhook | Send test email → check Netlify `nevisantea` function logs for `email.delivered` |
| 3. wacrm health | `GET https://nevisan-crm.netlify.app/api/health` → `status: ok`, `database: ok` |
| 4. WhatsApp config | `GET /api/whatsapp/config` with owner cookie → `connected: true`, `waba_subscription.subscribed: true` |
| 5. Webhook verify | `GET /api/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=...&hub.challenge=123` → echoes `123` |
| 6. Templates | `GET /api/whatsapp/templates/sync` or wacrm → Templates shows 13 rows (8 Nevisan + 5 legacy), all APPROVED |
| 7. Automations | `GET /api/automations` → 13 active Nevisan automations |
| 8. Cron | `GET /api/automations/cron` with `x-cron-secret` → `{"processed":0,"expired":0,"requeued":0}` |
| 9. Coupon flow | Send `WELCOME100-A1B2C3` from WhatsApp → contact tagged `welcome-credit`, `welcome_code` stored, `welcome_credit_applied` sent, `automation_logs` row recorded |
| 10. Brew help | Send `how to brew` → one reply with the brew method + PDF link (no duplicate menu reply) |
| 11. Brew guide send | Apply tag `order-placed` to a contact → `brew_guide` template send logged, contact tagged `brew-guide-sent` |
| 12. Frontend popup | Incognito → exit intent / scroll 50% / wait 30s → popup appears → email submitted → welcome email arrives |

---

## 💰 **Cost Summary**

| Service | Monthly Cost |
|---------|--------------|
| GitHub Pages | Free |
| Netlify (two sites) | Free tier |
| Resend | Free (3K emails/mo) |
| Supabase | Free (500MB) |
| **Total** | **₹0** (until traffic outgrows free tiers) |

---

## 🔧 **Troubleshooting**

| Issue | Fix |
|-------|-----|
| Popup not showing | Check `nev_capture_dismissed` cookie; clear cookies; check console for JS errors |
| Email not sending | Verify `RESEND_API_KEY`, Resend domain verification, and Netlify `nevisantea` logs |
| Resend webhook 401 | Check `RESEND_WEBHOOK_SECRET` matches the Svix secret; signatures expire after 5 minutes |
| Webhook verify fails | Confirm Meta callback verify token equals `whatsapp_config.webhook_verify_token` (`nevisan-webhook-verify-2026`) |
| Template send fails | Ensure template is `APPROVED` in wacrm and variables match the approved body; avoid variable-header templates from automations |
| Automation doesn't fire | Check `is_active`, trigger type/config, contact ownership, and `automation_logs` |
| Cron returns 401 | Confirm `AUTOMATION_CRON_SECRET` matches between Netlify env and the scheduled function caller |
| Duplicate replies | A message can match multiple automations; keep `keyword_match` sets disjoint. Customer-facing replies use keyword triggers while `first_inbound_message` only runs the silent New Lead Tagger. |
| Outbound/test sends return `(#131030) Recipient phone number not in allowed list` | Meta app is in Development mode. Add the recipient number under Meta app → WhatsApp → API Setup (allowlist) or switch the app live; production sends to arbitrary customers require a live app/business verification. |

---

## 📞 **Support**

- **Resend issues:** Resend dashboard → Logs
- **wacrm issues:** wacrm dashboard → Automations → Runs log
- **Netlify functions:** Netlify dashboard → Functions → Logs
- **Meta template rejection:** wacrm → Templates → View rejection reason
