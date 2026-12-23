(() => {
  const data = window.NIEUWS_DATA;
  const labels = { recensies: 'Recensies', interviews: 'Interviews', filmnieuws: 'Filmnieuws' };
  const chosen = document.body.dataset.rubriek;
  function card(item, key) {
    const article = document.createElement('article'); article.className = 'press-card';
    const meta = document.createElement('p'); meta.className = 'article-kicker';
    const date = new Date(item.date); meta.textContent = item.source + (item.language === 'EN' ? ' · Engels' : '') + (isNaN(date) ? '' : ' · ' + date.toLocaleDateString('nl-BE'));
    const title = document.createElement('h3'); title.textContent = item.title; article.append(meta, title);
    if (key === 'recensies' && item.rating) { const stars = document.createElement('p'); stars.className = 'review-rating'; stars.textContent = item.rating; stars.setAttribute('aria-label', 'Beoordeling: ' + item.rating); article.append(stars); } else if (key === 'recensies') { const note = document.createElement('p'); note.className = 'rating-unavailable'; note.textContent = 'Beoordeling bij de bron'; article.append(note); }
    const link = document.createElement('a'); link.className = 'text-link'; link.href = item.url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'Lees bij ' + item.source + ' ↗'; article.append(link); return article;
  }
  function group(key, limit) {
    const wrap = document.createElement('div'); wrap.className = 'news-category news-category-' + key; wrap.id = key;
    const head = document.createElement('div'); head.className = 'section-heading';
    const h = document.createElement('h2'); if (!chosen) { const a = document.createElement('a'); a.href = key + '.html'; a.className = 'category-heading-link'; a.textContent = labels[key]; h.append(a); } else { h.textContent = labels[key]; } head.append(h);
    if (!chosen) { const all = document.createElement('a'); all.className = 'text-link'; all.href = key + '.html'; all.textContent = 'Bekijk alle ' + labels[key].toLowerCase() + ' ↗'; head.append(all); }
    wrap.append(head); const grid = document.createElement('div'); grid.className = 'article-grid';
    const items = (data?.categories?.[key] || []).slice(0, limit);
    if (!items.length) { const p = document.createElement('p'); p.textContent = 'Er zijn momenteel geen passende artikelen gevonden. Probeer het later opnieuw.'; grid.append(p); }
    items.forEach(item => grid.append(card(item, key))); wrap.append(grid); return wrap;
  }
  const container = document.getElementById('lokaal-nieuws'); if (!container) return;
  if (!data) { container.textContent = 'Nieuws is nog niet beschikbaar. Voer update_news.py uit om artikelen op te halen.'; return; }
  const updated = document.createElement('p'); updated.className = 'article-kicker'; updated.textContent = 'Laatst bijgewerkt: ' + new Date(data.updated).toLocaleString('nl-BE'); container.append(updated);
  if (chosen && labels[chosen]) container.append(group(chosen)); else Object.keys(labels).forEach(key => container.append(group(key, 3)));
})();
