/**
 * Nevisan Tea Service Worker
 *
 * Caches the application shell and key pages for offline / repeat visits.
 * Strategy: Cache-first for static assets, network-first for HTML pages.
 */

const CACHE_NAME = 'nevisan-v1';
const STATIC_ASSETS = [
  '/',
  '/site-polish.css?v=6',
  '/tea-programmatic.css?v=1',
  '/order-policy.css?v=1',
  '/brand-system.css?v=1',
  '/brand-shell.js?v=1',
  '/consent.js?v=2',
  '/nevisan-logo.jpeg',
  '/hero-bg.jpg',
  '/favicon.ico',
  '/apple-touch-icon.png',
];

// Install: cache static assets
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(STATIC_ASSETS);
    }).catch((err) => {
      console.warn('[Nevisan SW] Install cache failed:', err);
    })
  );
  self.skipWaiting();
});

// Activate: clean old caches
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.filter((name) => name !== CACHE_NAME)
          .map((name) => caches.delete(name))
      );
    }).then(() => self.clients.claim())
  );
});

// Fetch: network-first for HTML, cache-first for assets
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // Only handle same-origin requests
  if (url.origin !== self.location.origin) {
    return;
  }

  // HTML pages: network-first, fall back to cache
  if (request.destination === 'document') {
    event.respondWith(
      fetch(request).then((response) => {
        // Clone response to cache it
        const cloned = response.clone();
        caches.open(CACHE_NAME).then((cache) => {
          cache.put(request, cloned);
        });
        return response;
      }).catch(() => {
        return caches.match(request).then((cached) => {
          if (cached) {
            return cached;
          }
          // Offline fallback for any page
          return caches.match('/');
        });
      })
    );
    return;
  }

  // Static assets: cache-first
  event.respondWith(
    caches.match(request).then((cached) => {
      if (cached) {
        return cached;
      }
      return fetch(request).then((response) => {
        const cloned = response.clone();
        caches.open(CACHE_NAME).then((cache) => {
          cache.put(request, cloned);
        });
        return response;
      });
    })
  );
});
