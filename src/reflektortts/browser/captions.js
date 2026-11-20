// The browser's script in YouTube's pages: sends ReflektorTTS the caption track the player downloads,
// with every line and word and their times, and the video's time and whether it plays. It only
// reads: it changes nothing in the page.
(() => {
  "use strict";
  if (window.top !== window || !/(^|\.)youtube\.com$/.test(location.hostname)) {
    return;
  }
  const HANDLER = "reflektortts";
  const TRACK_PATH = "/api/timedtext";
  const TIME_MS = 250;

  // wx offers the handler as window.<name> on Edge, and WebKitGTK as webkit.messageHandlers.<name>.
  function send(message) {
    const channel = window[HANDLER] || window.webkit?.messageHandlers?.[HANDLER];
    if (channel) {
      channel.postMessage(JSON.stringify(message));
    }
  }

  function isTrack(url) {
    try {
      return new URL(url, location.href).pathname === TRACK_PATH;
    } catch {
      return false;
    }
  }

  function sendTrack(url, body) {
    send({ type: "track", url: new URL(url, location.href).href, body });
  }

  // The player downloads tracks with XMLHttpRequest or fetch: both are watched.
  const open = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url, ...rest) {
    if (isTrack(url)) {
      this.addEventListener("load", () => {
        if (this.status === 200 && (this.responseType === "" || this.responseType === "text")) {
          sendTrack(url, this.responseText);
        }
      });
    }
    return open.call(this, method, url, ...rest);
  };
  const fetchPage = window.fetch;
  window.fetch = function (resource, ...rest) {
    const url = resource instanceof Request ? resource.url : String(resource);
    const answer = fetchPage.call(this, resource, ...rest);
    if (isTrack(url)) {
      answer.then((response) => response.ok && response.clone().text().then((body) => sendTrack(url, body))).catch(() => {});
    }
    return answer;
  };

  // The video's time, whenever it or the pause changes; YouTube keeps one video element while
  // the user moves from video to video, but it may come after this script.
  let last = null;
  setInterval(() => {
    const video = document.querySelector("video");
    if (!video) {
      return;
    }
    const time = { type: "time", seconds: video.currentTime, paused: video.paused };
    if (!last || last.seconds !== time.seconds || last.paused !== time.paused) {
      last = time;
      send(time);
    }
  }, TIME_MS);
})();
