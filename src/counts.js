;(() => {
  if (location.origin !== 'https://estadoenclaro.com' || window.top !== window.self) return;
  const optedOut = () => navigator.globalPrivacyControl ||
    [navigator.doNotTrack, window.doNotTrack, navigator.msDoNotTrack].some(v => /^(1|yes)$/i.test(v));
  if (optedOut()) return;
  function count(body) {
    if (optedOut()) return;
    try {
      fetch('https://counts.estadoenclaro.com/v1/count', {
        method: 'POST', body, credentials: 'omit', referrerPolicy: 'no-referrer',
        redirect: 'error', keepalive: true, headers: {'Content-Type': 'text/plain'},
      }).catch(() => {});
    } catch { /* The page works without counters. */ }
  }
  function source() {
    const tag = new URLSearchParams(location.search).get('utm_source')?.toLowerCase();
    if (['google','whatsapp','x','instagram','facebook','github','enclaro'].includes(tag)) return tag;
    if (!document.referrer) return 'direct';
    try {
      const host = new URL(document.referrer).hostname;
      if (/(^|\.)google\.(com|[a-z]{2}|(?:com|co)\.[a-z]{2})$/.test(host)) return 'google';
      const channels = {'x.com':'x','t.co':'x','twitter.com':'x','whatsapp.com':'whatsapp',
        'wa.me':'whatsapp','facebook.com':'facebook','instagram.com':'instagram',
        'github.com':'github','estadoenclaro.com':'enclaro'};
      for (const [domain, name] of Object.entries(channels)) {
        if (host === domain || host.endsWith('.' + domain)) return name;
      }
    } catch { /* Unrecognized source. */ }
    return 'other';
  }
  count('visit:' + source());
  document.addEventListener('click', event => {
    if (event.target.closest('#empadronate a.visit')) count('e:empadronate');
    else if (event.target.closest('#desregulacion a.visit')) count('e:desregulacion');
    else if (event.target.closest('a.org')) count('e:code');
  }, true);
})();
