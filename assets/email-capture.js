(function() {
  'use strict';
  
  // Config
  const CONFIG = {
    scrollTrigger: 0.5,      // 50% scroll
    timeDelay: 30000,        // 30 seconds
    cookieName: 'nev_capture_dismissed',
    cookieExpiryDays: 30,
    // nevisan.in is served by GitHub Pages (static only), so the serverless
    // function lives on the Netlify site. Absolute URL works from any origin
    // (the function returns Access-Control-Allow-Origin: *).
    apiEndpoint: 'https://nevisantea.netlify.app/.netlify/functions/capture-email'
  };
  
  // Elements
  const overlay = document.getElementById('nevCaptureOverlay');
  const modal = document.getElementById('nevCaptureModal');
  const closeBtn = document.getElementById('nevCaptureClose');
  const form = document.getElementById('nevCaptureForm');
  const emailInput = document.getElementById('nevCaptureEmail');
  const submitBtn = document.getElementById('nevCaptureSubmit');
  const toast = document.getElementById('nevCaptureToast');
  
  // State
  let hasShown = false;
  let scrollHandler = null;
  let timeTriggered = false;
  
  // Utils
  function getCookie(name) {
    const match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'));
    return match ? match[2] : null;
  }
  function setCookie(name, value, days) {
    const expires = new Date(Date.now() + days * 864e5).toUTCString();
    document.cookie = name + '=' + value + '; expires=' + expires + '; path=/; SameSite=Lax';
  }
  function showToast(message, type = 'success') {
    toast.textContent = message;
    toast.className = 'nev-capture-toast ' + type + ' is-visible';
    setTimeout(() => { toast.classList.remove('is-visible'); }, 4000);
  }
  function openModal() {
    if (hasShown || getCookie(CONFIG.cookieName)) return;
    hasShown = true;
    overlay.classList.add('is-open');
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    overlay.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
    emailInput.focus();
    // Track impression
    if (typeof gtag === 'function') gtag('event', 'email_capture_impression', { event_category: 'engagement' });
  }
  function closeModal() {
    overlay.classList.remove('is-open');
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    overlay.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }
  function dismissPermanently() {
    setCookie(CONFIG.cookieName, '1', CONFIG.cookieExpiryDays);
    closeModal();
  }
  
  // Triggers
  function onScroll() {
    const scrollPercent = (window.scrollY + window.innerHeight) / document.documentElement.scrollHeight;
    if (scrollPercent >= CONFIG.scrollTrigger) {
      openModal();
      window.removeEventListener('scroll', scrollHandler);
      scrollHandler = null;
    }
  }
  function onMouseLeave(e) {
    if (e.clientY <= 0 && !hasShown) openModal(); // Exit intent
  }
  function onTimeDelay() {
    if (!hasShown && !timeTriggered) {
      timeTriggered = true;
      openModal();
    }
  }
  
  // Form submit
  async function onSubmit(e) {
    e.preventDefault();
    const email = emailInput.value.trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      emailInput.setAttribute('aria-invalid', 'true');
      emailInput.focus();
      return;
    }
    submitBtn.disabled = true;
    submitBtn.textContent = 'Subscribing...';
    try {
      const res = await fetch(CONFIG.apiEndpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          email, 
          source: 'website_popup',
          utm_source: new URLSearchParams(window.location.search).get('utm_source') || 'direct',
          utm_medium: new URLSearchParams(window.location.search).get('utm_medium') || 'organic',
          utm_campaign: new URLSearchParams(window.location.search).get('utm_campaign') || 'email_capture',
          page_url: window.location.href,
          referrer: document.referrer
        })
      });
      if (res.ok) {
        const data = await res.json();
        showToast('✅ Brew guide sent! Check your inbox + WhatsApp for ₹100 credit.');
        if (data.whatsapp_link) {
          setTimeout(() => { window.open(data.whatsapp_link, '_blank'); }, 1500);
        }
        dismissPermanently();
        // Track conversion
        if (typeof gtag === 'function') gtag('event', 'email_capture_conversion', { event_category: 'engagement', value: 100 });
        if (typeof fbq === 'function') fbq('track', 'Lead', { content_name: 'brew_guide' });
      } else {
        const err = await res.json().catch(() => ({ message: 'Subscription failed' }));
        showToast('❌ ' + (err.message || 'Something went wrong. Try again.'), 'error');
      }
    } catch (err) {
      showToast('❌ Network error. Check connection and try again.', 'error');
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = 'Get Guide';
    }
  }
  
  // Footer newsletter form (separate, persistent)
  function initFooterForm() {
    const footerForm = document.getElementById('nevFooterEmailForm');
    if (!footerForm) return;
    footerForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const input = footerForm.querySelector('input[type="email"]');
      const btn = footerForm.querySelector('button[type="submit"]');
      const email = input.value.trim().toLowerCase();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return;
      btn.disabled = true; btn.textContent = 'Subscribing...';
      try {
        await fetch(CONFIG.apiEndpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, source: 'footer_newsletter' })
        });
        showToast('Subscribed! Brew guide coming to your inbox.');
        input.value = '';
      } catch { showToast('Error. Try again.', 'error'); }
      finally { btn.disabled = false; btn.textContent = 'Subscribe'; }
    });
  }
  
  // Init
  function init() {
    // Already subscribed?
    if (getCookie(CONFIG.cookieName)) return;
    
    // Event listeners
    closeBtn.addEventListener('click', dismissPermanently);
    overlay.addEventListener('click', dismissPermanently);
    form.addEventListener('submit', onSubmit);
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') dismissPermanently(); });
    
    // Triggers
    scrollHandler = onScroll;
    window.addEventListener('scroll', scrollHandler, { passive: true });
    document.addEventListener('mouseleave', onMouseLeave);
    setTimeout(onTimeDelay, CONFIG.timeDelay);
    
    // Footer form
    initFooterForm();
    
    // Track scroll depth for analytics
    let maxScroll = 0;
    window.addEventListener('scroll', () => {
      const pct = Math.round((window.scrollY + window.innerHeight) / document.documentElement.scrollHeight * 100);
      if (pct > maxScroll) maxScroll = pct;
    }, { passive: true });
    window.addEventListener('beforeunload', () => {
      if (typeof gtag === 'function') gtag('event', 'scroll_depth', { event_category: 'engagement', value: maxScroll });
    });
  }
  
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
