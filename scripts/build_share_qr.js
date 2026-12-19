// Build print-ready QR codes for the Nevisan customer-acquisition kit.
// PNG (raster, for printing) and SVG (vector, for packaging/design work).
const fs = require('fs');
const path = require('path');
const QR = require('qrcode');

const OUT = process.argv[2] || __dirname;
const FOREST = '#15271b';
const TARGETS = {
  collection: 'https://nevisan.in/',
  checkout: 'https://nevisan.in/checkout/',
  quiz: 'https://nevisan.in/quiz/',
  compare: 'https://nevisan.in/compare/',
  journal: 'https://nevisan.in/journal/',
  bulk: 'https://nevisan.in/bulk/',
  whatsapp: 'https://wa.me/919864245687?text=Hi%20Nevisan%2C%20I%27d%20like%20to%20order%20some%20tea.',
  review: 'https://nevisan.in/reviews/',
};

function svg(url) {
  const qr = QR.create(url, { errorCorrectionLevel: 'M' });
  const size = qr.modules.size;
  const data = qr.modules.data;
  let rects = '';
  for (let row = 0; row < size; row++) {
    for (let col = 0; col < size; col++) {
      if (data[row * size + col]) rects += `M${col} ${row}h1v1h-1z`;
    }
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}" role="img" aria-label="QR code: ${url}"><rect width="${size}" height="${size}" fill="#fff"/><path d="${rects}" fill="${FOREST}"/></svg>\n`;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  for (const [name, url] of Object.entries(TARGETS)) {
    await QR.toFile(path.join(OUT, name + '.png'), url, { width: 900, margin: 2, errorCorrectionLevel: 'M', color: { dark: FOREST, light: '#ffffff' } });
    fs.writeFileSync(path.join(OUT, name + '.svg'), svg(url));
    console.log(name, url);
  }
})();
