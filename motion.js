/* Nevisan motion layer: scroll reveals, hero drift and a reading-progress rail.
   Shared by every brand-unified page. Progressive enhancement only: without JS
   or with reduced motion the page renders exactly as before. */
(function () {
  'use strict';

  const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function reveal() {
    const targets = [...document.querySelectorAll(
      '.brand-unified :is(.journal-section, .journal-cover, .post-item, .polish-card, ' +
      '.product-section, .faq-section-block, .review-card, .signature-story, .signature-gallery, ' +
      '.lux-tea-card, .quiz-card, .panel, .pricing-card, .inquiry-form)'
    )];
    if (!targets.length) return;
    if (reduced()) return; // no motion: leave the page exactly as it is
    targets.forEach(node => node.classList.add('nev-reveal'));
    let frame = 0;
    const check = () => {
      frame = 0;
      const limit = window.innerHeight * 0.85;
      for (let i = targets.length - 1; i >= 0; i--) {
        const node = targets[i];
        // Reveal when the element is in the viewport or already above it.
        if (node.getBoundingClientRect().top < limit) {
          node.classList.add('nev-reveal-in');
          targets.splice(i, 1);
        }
      }
      if (!targets.length) window.removeEventListener('scroll', onScroll);
    };
    const onScroll = () => { if (!frame) frame = requestAnimationFrame(check); };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll, { passive: true });
    check();
  }

  function progress() {
    if (reduced()) return;
    const rail = document.createElement('div');
    rail.className = 'nev-progress';
    rail.setAttribute('aria-hidden', 'true');
    document.body.appendChild(rail);
    let frame = 0;
    const update = () => {
      frame = 0;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = max > 0 ? Math.min(1, window.scrollY / max) : 0;
      rail.style.transform = `scaleX(${ratio})`;
    };
    window.addEventListener('scroll', () => { if (!frame) frame = requestAnimationFrame(update); }, { passive: true });
    window.addEventListener('resize', update, { passive: true });
    update();
  }

  function heroDrift() {
    const hero = document.querySelector('.cinematic-hero__backdrop img, .polish-hero, .hero-quiz-banner, .hero-reviews');
    if (!hero || reduced()) return;
    let frame = 0;
    window.addEventListener('scroll', () => {
      if (frame) return;
      frame = requestAnimationFrame(() => {
        frame = 0;
        const y = Math.min(window.scrollY, window.innerHeight) * 0.12;
        hero.style.setProperty('--nev-hero-shift', `${y}px`);
      });
    }, { passive: true });
  }

  function start() {
    reveal();
    progress();
    heroDrift();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
