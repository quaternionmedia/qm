/* A page that does not answer is the browser's own, where no script runs and so no
 * ring opens. `lost.html` stands in for it. */
'use strict';
chrome.webNavigation.onErrorOccurred.addListener(({ tabId, frameId, url, error }) => {
  if (frameId !== 0 || error === 'net::ERR_ABORTED' || !/^https?:/.test(url)) return;
  chrome.tabs.update(tabId, { url: chrome.runtime.getURL(`lost.html?${new URLSearchParams({ at: url })}`) });
});
