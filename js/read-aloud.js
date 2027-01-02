// Read aloud: the player of an article that has a recording.
//
// Such a page carries <script type="application/json" id="leap-audio">: the
// voices, each with its sound file, its length and "starts", the second at
// which each part of the text begins. data-say="N" on an element says that it
// is read from starts[N]. Several elements may share an N, and an N may have no
// element. Every other page carries nothing, and this file stops at once.
// The sound is a real <audio>, so it keeps playing with the phone locked, and
// nothing is fetched until the reader asks to listen.
//
// For js/reading-bar.js: <html> has the class "is-listening" while the player
// is open, and a small Listen button goes into [data-listen-slot] if there is one.
(function () {
  "use strict";
  var source = document.getElementById("leap-audio");
  if (!source) return;
  var data, names;
  try {
    data = JSON.parse(source.textContent);
    names = Object.keys(data.voices).filter(function (k) {
      var v = data.voices[k];
      return v.src && v.seconds > 0 && v.starts && v.starts.length;
    });
  } catch (e) { return; }
  if (!names.length) return;

  var SPEEDS = [0.75, 1, 1.25, 1.5, 2];
  var root = document.documentElement;
  var opener = document.querySelector(".leap-listen");
  var parts = [];                       // N -> the elements read from starts[N]
  document.querySelectorAll("[data-say]").forEach(function (el) {
    var n = +el.getAttribute("data-say");
    (parts[n] = parts[n] || []).push(el);
  });

  function kept(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function keep(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* private window */ } }

  var voice = [kept("leap-listen-voice"), data["default"], names[0]].filter(function (v) { return names.indexOf(v) >= 0; })[0];
  var speed = SPEEDS.indexOf(+kept("leap-listen-speed"));
  if (speed < 0) speed = 1;

  var audio = null, bar = null, mini = null, ui = {};
  var at = 0;              // where we are, in seconds
  var pending = null;      // a place asked for before the file could take it
  var heard = null;        // the N being read
  var dragging = false, failed = false, cameFrom = null;

  function now() { return data.voices[voice]; }
  function part(t) {                    // the last start at or before t
    var s = now().starts, i = 0;
    while (i + 1 < s.length && s[i + 1] <= t + 0.05) i++;
    return i;
  }
  function clock(t) { return Math.floor(t / 60) + ":" + String(Math.floor(t % 60)).padStart(2, "0"); }
  function minutes() { return Math.max(1, Math.round(now().seconds / 60)) + " min"; }
  function kind(k) { return data.voices[k].kind || data.voices[k].name || k; }
  function nextVoice() { return names[(names.indexOf(voice) + 1) % names.length]; }

  // ---- the words ---------------------------------------------------------
  function first(n) { return n === null ? null : (parts[n] || [])[0] || null; }
  function seen(el) {
    var r = el.getBoundingClientRect();
    return r.bottom > 70 && r.top < window.innerHeight - 90;
  }
  function show(el) {
    var r = el.getBoundingClientRect();
    if (r.top > 110 && r.bottom < window.innerHeight - 130) return;
    var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollBy({ top: r.top - 150, behavior: calm ? "auto" : "smooth" });
  }
  function light(n, on) {
    (parts[n] || []).forEach(function (el) { el.classList.toggle("is-heard", on); });
  }
  // follow: scroll to it, unless the reader has left the voice and gone elsewhere
  function mark(follow) {
    var n = part(at);
    if (n === heard) return;
    var was = first(heard), with_it = !was || seen(was);
    if (heard !== null) light(heard, false);
    heard = n;
    light(n, true);
    if (follow && with_it && first(n)) show(first(n));
  }
  function where() {                    // the section being read
    for (var i = part(at); i >= 0; i--) {
      var head = (parts[i] || []).filter(function (el) { return /^H[2-6]$/.test(el.tagName); }).pop();
      if (head) return head.textContent.trim();
    }
    return parts.length ? "Introduction" : "";
  }

  // ---- what the bar says -------------------------------------------------
  function say(el, text) { if (el.textContent !== text) el.textContent = text; }
  function paint() {
    if (!bar) return;
    var len = now().seconds, playing = !audio.paused && !failed;
    ui.line.max = Math.round(len);
    if (!dragging) ui.line.value = Math.round(at);
    ui.line.style.setProperty("--at", (Math.min(at / len, 1) * 100).toFixed(2) + "%");
    ui.line.setAttribute("aria-valuetext", clock(at) + " of " + clock(len));
    bar.classList.toggle("has-failed", failed);
    say(ui.clock, failed ? "Sound did not load" : clock(at) + " / " + clock(len));
    say(ui.where, where());
    ui.icon.setAttribute("d", playing ? "M3 2h3.500v12H3zM9.500 2H13v12H9.500z" : "M3.500 1.500v13l11-6.500z");
    ui.play.setAttribute("aria-label", failed ? "Try again" : playing ? "Pause" : "Play");
  }
  function paintChoices() {
    var rate = SPEEDS[speed] + "\u00d7";
    say(ui.rate, rate);
    say(ui.speed, rate);
    ui.speed.setAttribute("aria-label", "Speed " + SPEEDS[speed] + " times. Speed and voice");
    ui.slower.setAttribute("aria-disabled", speed === 0);
    ui.faster.setAttribute("aria-disabled", speed === SPEEDS.length - 1);
    if (ui.voice) {
      var other = "Switch to the " + kind(nextVoice()).toLowerCase() + " voice";
      say(ui.voiceName, kind(voice));
      ui.voice.setAttribute("aria-label", kind(voice) + " voice. " + other);
      ui.voice.title = other;
    }
    if (opener) say(opener.querySelector(".leap-listen-min"), minutes());
  }

  // ---- the sound ----------------------------------------------------------
  function speedUp() { audio.defaultPlaybackRate = audio.playbackRate = SPEEDS[speed]; }
  function load() {
    failed = false;
    pending = at;                       // taken up when the file's length is known
    audio.src = now().src;
    speedUp();                          // a new file forgets the speed
  }
  function play() {
    if (failed || !audio.getAttribute("src")) load();
    var started = audio.play();
    // a pause or a change of voice cuts a play() short: that is not a failure
    if (started) started.catch(function (e) { if (e.name !== "AbortError") fail(); });
  }
  function toggle() { if (audio.paused || failed) play(); else audio.pause(); }
  function fail() { failed = true; audio.pause(); paint(); }
  // follow: keep the words in view if the reader was with them
  function seek(t, follow) {
    at = Math.max(0, Math.min(now().seconds - 0.5, t));
    if (audio.readyState) audio.currentTime = at;
    else pending = at;
    mark(follow);
    paint();
    position();
  }
  function change() {                   // the other voice, at the same place in the text
    var was = now(), next = nextVoice(), is = data.voices[next];
    var i = part(at), end = function (v) { return i + 1 < v.starts.length ? v.starts[i + 1] : v.seconds; };
    var through = (at - was.starts[i]) / (end(was) - was.starts[i]) || 0;
    var playing = !audio.paused;
    i = Math.min(i, is.starts.length - 1);
    at = is.starts[i] + Math.max(0, Math.min(1, through)) * (end(is) - is.starts[i]);
    voice = next;
    keep("leap-listen-voice", voice);
    load();
    if (playing) play();
    paintChoices();
    paint();
  }
  function rate(step) {
    speed = Math.max(0, Math.min(SPEEDS.length - 1, speed + step));
    keep("leap-listen-speed", SPEEDS[speed]);
    speedUp();
    paintChoices();
  }

  // ---- the phone's lock screen and headphones ------------------------------
  function session() {
    if (!("mediaSession" in navigator) || !window.MediaMetadata) return;
    var title = document.querySelector("#title-block-header h1");
    var authors = Array.prototype.map.call(document.querySelectorAll('meta[name="author"]'), function (m) { return m.content; });
    var picture = document.querySelector(".leap-article-header-media img");
    navigator.mediaSession.metadata = new MediaMetadata({ title: title ? title.textContent.trim() : document.title,
      artist: authors.join(", "), album: "The Leap Journal",
      artwork: picture ? [{ src: picture.currentSrc || picture.src }] : [] });
    var actions = {
      play: play,
      pause: function () { audio.pause(); },
      stop: close,
      seekbackward: function (d) { seek(at - (d.seekOffset || 15), true); },
      seekforward: function (d) { seek(at + (d.seekOffset || 15), true); },
      seekto: function (d) { seek(d.seekTime, true); }
    };
    Object.keys(actions).forEach(function (k) {
      try { navigator.mediaSession.setActionHandler(k, actions[k]); } catch (e) { /* not offered here */ }
    });
  }
  function position() {
    if (!("mediaSession" in navigator) || !navigator.mediaSession.setPositionState || !audio.duration) return;
    try {
      navigator.mediaSession.setPositionState({ duration: audio.duration, playbackRate: audio.playbackRate,
        position: Math.min(at, audio.duration) });
    } catch (e) { /* a position the browser will not take */ }
  }

  // ---- the bar itself -------------------------------------------------------
  function icon(size, path, look) {
    return '<svg aria-hidden="true" width="' + size + '" height="' + size + '" viewBox="0 0 16 16" ' + (look || 'fill="currentColor"') +
      '><path d="' + path + '"></path></svg>';
  }
  var STROKE = 'fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="square"';
  function skip(back) {
    var arc = back ? "M4.500 7.500A7.300 7.300 0 1 1 3.700 12M4.500 3v4.500H9" : "M17.500 7.500A7.300 7.300 0 1 0 18.300 12M17.500 3v4.500H13";
    return '<button type="button" class="leap-player-skip" data-do="' + (back ? "back" : "forward") + '" aria-label="' +
      (back ? "Back" : "Forward") + ' 15 seconds"><svg aria-hidden="true" width="26" height="26" viewBox="0 0 22 22" fill="none" ' +
      'stroke="currentColor" stroke-width="1.3"><path d="' + arc + '"></path><text x="11" y="14" text-anchor="middle" ' +
      'fill="currentColor" stroke="none" font-size="6.5" font-weight="600">15</text></svg></button>';
  }
  function build() {
    audio = new Audio();
    audio.preload = "none";
    bar = document.createElement("div");
    bar.className = "leap-player";
    bar.setAttribute("role", "region");
    bar.setAttribute("aria-label", "Read aloud");
    bar.hidden = true;
    bar.innerHTML =
      '<input class="leap-player-line" type="range" min="0" step="1" value="0" aria-label="Place in the recording">' +
      '<div class="leap-player-row">' + skip(true) +
      '<button type="button" class="leap-player-play" data-do="play">' + icon(16, "M3.500 1.500v13l11-6.500z") + '</button>' +
      skip(false) +
      '<div class="leap-player-info">' +
      '<button type="button" class="leap-player-where" data-do="where" title="Go to this place in the article"></button>' +
      '<span class="leap-player-clock"></span></div>' +
      '<div class="leap-player-options" id="leap-player-options" role="group" aria-label="Speed and voice">' +
      '<button type="button" class="leap-player-slower" data-do="slower" aria-label="Slower">\u2212</button>' +
      '<span class="leap-player-rate" aria-live="polite"></span>' +
      '<button type="button" class="leap-player-faster" data-do="faster" aria-label="Faster">+</button>' +
      (names.length > 1 ? '<button type="button" class="leap-player-voice" data-do="voice"><span></span>' +
        icon(16, "M2 5.500h11M10 2.500l3 3-3 3M14 10.500H3M6 7.500l-3 3 3 3", STROKE) + '</button>' : "") +
      '</div>' +
      '<button type="button" class="leap-player-speed" data-do="options" aria-expanded="false" aria-controls="leap-player-options"></button>' +
      '<button type="button" class="leap-player-close" data-do="close" aria-label="Stop listening and close">' +
      icon(16, "M3 3l10 10M13 3L3 13", STROKE) + '</button></div>';
    ["line", "play", "where", "clock", "options", "slower", "rate", "faster", "voice", "speed"].forEach(function (c) {
      ui[c] = bar.querySelector(".leap-player-" + c);
    });
    ui.icon = ui.play.querySelector("path");
    if (ui.voice) ui.voiceName = ui.voice.querySelector("span");
    if (!parts.length) ui.where.hidden = true;          // no marks: nowhere to name or go to
    document.body.appendChild(bar);

    var does = {
      play: toggle,
      back: function () { seek(at - 15, true); },
      forward: function () { seek(at + 15, true); },
      where: function () { if (first(heard)) show(first(heard)); },
      slower: function () { rate(-1); },
      faster: function () { rate(1); },
      voice: change,
      options: function () {            // the box comes before its button: take the keyboard into it
        var open = !ui.options.classList.contains("is-open");
        options(open);
        if (open) ui.slower.focus({ preventScroll: true });
      },
      close: close
    };
    bar.addEventListener("click", function (e) {
      var b = e.target.closest("[data-do]");
      if (b) does[b.getAttribute("data-do")]();
    });
    // dragging moves the highlight as it goes; the page follows when let go
    var followAfter = false;
    ui.line.addEventListener("input", function () {
      if (!dragging) followAfter = !first(heard) || seen(first(heard));
      dragging = true;
      seek(+ui.line.value, false);
    });
    ui.line.addEventListener("change", function () {
      dragging = false;
      if (followAfter && first(heard)) show(first(heard));
      paint();
    });
    audio.addEventListener("loadedmetadata", function () {
      if (pending) audio.currentTime = pending;
      pending = null;
      position();
    });
    audio.addEventListener("timeupdate", function () {
      if (pending !== null || audio.seeking || bar.hidden) return;
      at = audio.currentTime;
      mark(!dragging);
      paint();
    });
    ["play", "pause", "ended"].forEach(function (k) { audio.addEventListener(k, paint); });
    ["seeked", "ratechange", "play"].forEach(function (k) { audio.addEventListener(k, position); });
    audio.addEventListener("error", fail);
    session();
  }
  function options(open) {
    ui.options.classList.toggle("is-open", open);
    ui.speed.setAttribute("aria-expanded", open);
  }

  function open(from) {
    cameFrom = from;
    if (!bar) build();
    bar.hidden = false;
    root.classList.add("is-listening");
    if (mini) mini.hidden = true;
    paintChoices();
    mark(true);
    paint();
    play();
    ui.play.focus({ preventScroll: true });
  }
  function close() {
    if (!bar || bar.hidden) return;
    var inside = bar.contains(document.activeElement);
    audio.pause();
    options(false);
    bar.hidden = true;
    root.classList.remove("is-listening");
    if (heard !== null) light(heard, false);
    heard = null;
    if (mini) mini.hidden = false;
    if (inside && cameFrom) cameFrom.focus({ preventScroll: true });
  }

  // ---- the page -------------------------------------------------------------
  if (opener) {
    say(opener.querySelector(".leap-listen-min"), minutes());
    opener.hidden = false;
    opener.addEventListener("click", function () {
      if (bar && !bar.hidden) { play(); ui.play.focus({ preventScroll: true }); } else open(opener);
    });
  }
  // the reading bar may be made after this runs
  function offer() {
    var slot = document.querySelector("[data-listen-slot]");
    if (!slot) return false;
    mini = document.createElement("button");
    mini.type = "button";
    mini.className = "leap-listen-mini";
    mini.setAttribute("aria-label", "Listen to this article");
    mini.innerHTML = icon(14, "M3 1.500v13l11-6.500z") + "<span>Listen</span>";
    mini.hidden = root.classList.contains("is-listening");
    mini.addEventListener("click", function () { open(mini); });
    slot.appendChild(mini);
    return true;
  }
  if (!offer()) {
    var wait = new MutationObserver(function () { if (offer()) wait.disconnect(); });
    wait.observe(root, { childList: true, subtree: true });
  }

  // a click on a paragraph reads from there
  document.addEventListener("click", function (e) {
    if (!bar || bar.hidden || e.defaultPrevented || bar.contains(e.target)) return;
    if (ui.options.classList.contains("is-open")) { options(false); return; }
    if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (e.target.closest("a, button, input, select, textarea, label, summary, img") || String(window.getSelection())) return;
    var el = e.target.closest("[data-say]");
    if (!el) return;
    var n = +el.getAttribute("data-say");
    if (!(n < now().starts.length)) return;
    seek(now().starts[n], false);
    play();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || !bar || !ui.options.classList.contains("is-open")) return;
    options(false);
    ui.speed.focus();
  });
}());
