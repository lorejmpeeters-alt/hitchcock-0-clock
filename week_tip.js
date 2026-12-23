(() => {
  const section = document.querySelector('.weekly-tip');
  if (!section) return;
  const now = new Date();
  const month = now.getMonth() + 1, day = now.getDate();
  let tip;
  if (now < new Date(2026, 11, 28, 7)) {
    tip = { title: 'It’s a Wonderful Life', label: 'Kerstfilm', text: 'Een tijdloze kerstklassieker over gemeenschap, hoop en de betekenis van een mensenleven.', url: 'https://www.imdb.com/title/tt0038650/', poster: 'https://static.independent.co.uk/2021/12/15/16/Its_a_Wonderful_Life_%281946_poster%29.jpeg' };
  } else if (now < new Date(2027, 0, 4, 7)) {
    tip = { title: 'The Holdovers', label: 'Filmtip', text: 'Een norse leraar en een leerling blijven tijdens de kerstvakantie achter op hun kostschool.', url: 'https://www.imdb.com/title/tt14849194/', poster: 'https://image.tmdb.org/t/p/w500/ncAkayjDKBALwKVL66kDNwHaj72.jpg' };
  } else if (now < new Date(2027, 0, 11, 7)) {
    tip = { title: 'When Harry Met Sally...', label: 'Filmtip', text: 'Harry en Sally ontmoeten elkaar tijdens een autorit en bouwen door de jaren heen een bijzondere vriendschap op. Maar kan vriendschap uitgroeien tot liefde?', url: 'https://www.imdb.com/title/tt0098635/', poster: 'https://m.media-amazon.com/images/M/MV5BYmE3NTkzMTUtNjFjYi00YWI5LWI2YTctY2JmMTU2ZWRkMTkzXkEyXkFqcGc%40._V1_.jpg' };
  } else if (window.NIEUWS_DATA?.weekly_tip) {
    const item = window.NIEUWS_DATA.weekly_tip;
    tip = { title: item.title, label: 'Filmtip', text: item.description || item.title, rating: item.rating === 'Positieve recensie' ? '' : item.rating, url: item.url };
  } else if (month === 12 && day >= 1 && day <= 26) {
    tip = { title: 'It’s a Wonderful Life', label: 'Kerstfilm', text: 'Een tijdloze kerstklassieker over gemeenschap, hoop en de betekenis van een mensenleven.', url: 'https://www.imdb.com/title/tt0038650/', poster: 'https://static.independent.co.uk/2021/12/15/16/Its_a_Wonderful_Life_%281946_poster%29.jpeg' };
  } else if (month === 2 && day >= 7 && day <= 15) {
    tip = { title: 'Before Sunrise', label: 'Valentijnstip', text: 'Twee vreemden brengen samen een nacht door in Wenen. Een romantische film vol gesprekken en toevallige ontmoetingen.', url: 'https://www.imdb.com/title/tt0112471/', poster: 'https://www.harshmode.com/wp-content/uploads/2024/06/BeforeSunrise-scaled.jpg' };
  } else {
    const reviews = (window.NIEUWS_DATA?.categories?.recensies || []).filter(item => {
      const rating = item.rating || '';
      return (rating.match(/[★⭐🌟]/gu) || []).length >= 4 || /\b[45]\s*(?:\/|op|van de)\s*5\b|\b[45]\s+sterren\b/i.test(rating);
    });
    const week = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 604800000);
    const item = reviews.length ? reviews[week % Math.min(reviews.length, 12)] : null;
    if (item) tip = { title: item.title.replace(/[★☆⭐🌟½]+/gu, '').trim(), label: 'Filmtip', text: item.title, rating: item.rating, url: item.url };
    else tip = { title: 'Cinema Paradiso', label: 'Een geliefde filmklassieker', text: 'Een ode aan cinema, herinneringen en de kracht van verhalen op het grote scherm.', url: 'https://www.imdb.com/title/tt0095765/' };
  }
  const art = section.querySelector('.weekly-art'); art.className = 'weekly-art weekly-art-editorial'; art.replaceChildren();
  if (tip.poster) {
    const poster = document.createElement('img'); poster.className = 'weekly-poster-image'; poster.src = tip.poster; poster.alt = 'Filmposter voor ' + tip.title; poster.loading = 'lazy';
    poster.onerror = () => { poster.remove(); art.classList.add('weekly-poster-fallback'); };
    art.append(poster);
  } else {
    art.classList.add('weekly-poster-fallback');
    const posterLabel = document.createElement('span'); posterLabel.className = 'weekly-art-label'; posterLabel.textContent = 'HITCHCOCK-O-CLOCK · FILMTIP';
    const posterTitle = document.createElement('strong'); posterTitle.className = 'weekly-poster-title'; posterTitle.textContent = tip.title;
    const posterCaption = document.createElement('span'); posterCaption.className = 'weekly-poster-caption'; posterCaption.textContent = tip.label;
    art.append(posterLabel, posterTitle, posterCaption);
  }
  const copy = section.querySelector('.weekly-copy'); copy.replaceChildren();
  const eyebrow = document.createElement('p'); eyebrow.className = 'eyebrow'; eyebrow.textContent = 'Filmtip van de week · ' + tip.label;
  const heading = document.createElement('h2'); heading.textContent = tip.title;
  copy.append(eyebrow, heading);
  if (tip.rating) { const rating = document.createElement('div'); rating.className = 'press-rating'; rating.textContent = tip.rating; copy.append(rating); }
  const description = document.createElement('p'); description.textContent = tip.text;
  const link = document.createElement('a'); link.className = 'text-link'; link.href = tip.url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'Meer over deze film ↗'; copy.append(description, link);
})();
