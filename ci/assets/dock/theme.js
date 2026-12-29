// Before the page is drawn: the scheme this browser last chose, if it chose one.
try {
  const scheme = localStorage.getItem('qm:scheme')
  if (scheme === 'light' || scheme === 'dark') document.documentElement.dataset.scheme = scheme
} catch { /* storage refused: the default scheme */ }
