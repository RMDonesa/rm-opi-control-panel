/* go2rtc WebSocket MSE transport for instant CCTV playback over HTTPS/Cloudflare.
 * Connects to /cctv-ws?src=<stream> (proxied by NPM to go2rtc /api/ws), negotiates
 * video-only fMP4 codecs, and streams frames directly into MediaSource/ManagedMediaSource.
 * Falls back cleanly to HLS if WebSocket/MSE is unavailable or stalls before first frame. */
(function (root) {
  'use strict';

  const H264_CODECS = [
    'avc1.640029', // H.264 High 4.1
    'avc1.64002A', // H.264 High 4.2
    'avc1.640033', // H.264 High 5.1
    'avc1.4D0029', // H.264 Main 4.1
    'avc1.42E01E'  // H.264 Baseline 3.0
  ];
  const HEVC_CODECS = [
    'hvc1.1.6.L153.B0',
    'hev1.1.6.L120.B0'
  ];
  const FIRST_MEDIA_TIMEOUT_MS = 6500;
  const MAX_QUEUE_BYTES = 3 * 1024 * 1024;
  const LIVE_DRIFT_MAX_S = 2.6;
  const LIVE_EDGE_OFFSET_S = 0.35;
  const TRIM_BEHIND_S = 15;
  const TRIM_KEEP_S = 5;
  const WS_COOLDOWN_MS = 30000;

  let wsCooldownUntil = 0;

  function getMediaSourceCtor() {
    // Only use standard MediaSource (Android Chrome, Desktop). On iPhone Safari,
    // ManagedMediaSource stalls with multi-tile live fMP4; iOS uses native HLS instead.
    return root.MediaSource || null;
  }

  function extractStreamName(hlsUrl) {
    if (!hlsUrl || typeof hlsUrl !== 'string') return '';
    const m = hlsUrl.match(/\/cctv\/([a-zA-Z0-9_-]+)\//);
    return m ? m[1] : '';
  }

  function buildSupportedCodecs(MS, streamName) {
    if (!MS || typeof MS.isTypeSupported !== 'function') return [];
    const list = streamName && streamName.endsWith('_high')
      ? H264_CODECS.concat(HEVC_CODECS)
      : H264_CODECS;
    return list.filter((c) => {
      try { return MS.isTypeSupported('video/mp4; codecs="' + c + '"'); }
      catch (e) { return false; }
    });
  }

  function buildWsUrl(streamName, loc) {
    const l = loc || root.location;
    const proto = l.protocol === 'https:' ? 'wss:' : 'ws:';
    return proto + '//' + l.host + '/cctv-ws?src=' + encodeURIComponent(streamName);
  }

  function isSupported() {
    if (typeof WebSocket === 'undefined') return false;
    if (Date.now() < wsCooldownUntil) return false;
    const MS = getMediaSourceCtor();
    return buildSupportedCodecs(MS, 'cam_low').length > 0;
  }

  function attach(video, streamName, callbacks) {
    const cb = callbacks || {};
    const MS = getMediaSourceCtor();
    const codecs = buildSupportedCodecs(MS, streamName);
    if (!MS || !codecs.length || typeof WebSocket === 'undefined') {
      if (cb.onFallback) cb.onFallback('mse-unsupported');
      return null;
    }

    let closed = false;
    let opened = false;
    let gotMedia = false;
    let ws = null;
    let ms = null;
    let sb = null;
    let objectUrl = null;
    let queue = [];
    let queueBytes = 0;
    let firstTimer = null;

    function clearFirstTimer() {
      if (firstTimer) { clearTimeout(firstTimer); firstTimer = null; }
    }

    function destroy() {
      if (closed) return;
      closed = true;
      clearFirstTimer();
      queue = [];
      queueBytes = 0;
      if (ws) {
        ws.onopen = ws.onmessage = ws.onerror = ws.onclose = null;
        try { ws.close(); } catch (e) {}
        ws = null;
      }
      if (sb) {
        try { sb.onupdateend = sb.onerror = null; } catch (e) {}
        sb = null;
      }
      if (ms) {
        try { if (ms.readyState === 'open') ms.endOfStream(); } catch (e) {}
        ms = null;
      }
      if (objectUrl) {
        try { URL.revokeObjectURL(objectUrl); } catch (e) {}
        objectUrl = null;
      }
      try { video.srcObject = null; } catch (e) {}
    }

    function fail(reason, allowCooldown) {
      if (closed) return;
      const hadMedia = gotMedia;
      destroy();
      if (!hadMedia) {
        if (allowCooldown) wsCooldownUntil = Date.now() + WS_COOLDOWN_MS;
        if (cb.onFallback) cb.onFallback(reason);
      } else if (cb.onError) {
        cb.onError(reason);
      }
    }

    function mergeQueue() {
      if (queue.length === 1) {
        const one = queue[0];
        queue = [];
        queueBytes = 0;
        return one;
      }
      const merged = new Uint8Array(queueBytes);
      let offset = 0;
      for (let i = 0; i < queue.length; i++) {
        merged.set(queue[i], offset);
        offset += queue[i].byteLength;
      }
      queue = [];
      queueBytes = 0;
      return merged;
    }

    function maintainBuffer() {
      if (!sb || sb.updating || !sb.buffered || !sb.buffered.length) return;
      const start = sb.buffered.start(0);
      const end = sb.buffered.end(sb.buffered.length - 1);
      if (video.currentTime < start) {
        try { video.currentTime = Math.max(start, end - LIVE_EDGE_OFFSET_S); } catch (e) {}
      } else if (end - video.currentTime > LIVE_DRIFT_MAX_S) {
        try { video.currentTime = end - LIVE_EDGE_OFFSET_S; } catch (e) {}
      }
      if (video.paused && end > start) {
        video.play().catch(() => {});
      }
      if (video.currentTime - start > TRIM_BEHIND_S && !sb.updating) {
        try { sb.remove(start, video.currentTime - TRIM_KEEP_S); } catch (e) {}
      }
    }

    function flush() {
      if (closed || !sb || sb.updating || !ms || ms.readyState !== 'open') return;
      maintainBuffer();
      if (sb.updating) return;
      if (queue.length) {
        const buf = mergeQueue();
        try {
          sb.appendBuffer(buf);
        } catch (e) {
          if (e && e.name === 'QuotaExceededError' && sb.buffered && sb.buffered.length) {
            try {
              const s = sb.buffered.start(0);
              const eEnd = sb.buffered.end(sb.buffered.length - 1);
              if (eEnd - s > 2) { sb.remove(s, eEnd - 1); return; }
            } catch (err) {}
          }
          fail('append-error', false);
        }
      }
    }

    function startWs() {
      if (closed) return;
      try {
        ws = new WebSocket(buildWsUrl(streamName));
      } catch (e) {
        fail('ws-init-failed', true);
        return;
      }
      ws.binaryType = 'arraybuffer';
      firstTimer = setTimeout(() => fail('ws-timeout', false), FIRST_MEDIA_TIMEOUT_MS);

      ws.onopen = () => {
        if (closed) return;
        opened = true;
        if (cb.onProgress) cb.onProgress('BUFFERING', 35);
        try { ws.send(JSON.stringify({ type: 'mse', value: codecs.join(',') })); }
        catch (e) { fail('ws-send-failed', false); }
      };

      ws.onmessage = (ev) => {
        if (closed) return;
        if (typeof ev.data === 'string') {
          let msg;
          try { msg = JSON.parse(ev.data); } catch (e) { return; }
          if (msg.type === 'mse' && msg.value) {
            if (!ms || ms.readyState !== 'open') return;
            try {
              sb = ms.addSourceBuffer(msg.value);
              sb.mode = 'segments';
              sb.onupdateend = flush;
              sb.onerror = () => fail('sb-error', false);
              if (cb.onProgress) cb.onProgress('BUFFERING', 60);
              flush();
            } catch (e) {
              fail('codec-rejected', false);
            }
          } else if (msg.type === 'error') {
            fail('go2rtc-' + (msg.value || 'error'), false);
          }
          return;
        }

        if (ev.data instanceof ArrayBuffer) {
          if (!gotMedia) {
            gotMedia = true;
            clearFirstTimer();
            if (cb.onProgress) cb.onProgress('BUFFERING', 85);
            video.play().catch(() => {});
          }
          const chunk = new Uint8Array(ev.data);
          queue.push(chunk);
          queueBytes += chunk.byteLength;
          if (queueBytes > MAX_QUEUE_BYTES) {
            fail('buffer-overflow', false);
            return;
          }
          flush();
        }
      };

      ws.onerror = () => fail('ws-error', !opened);
      ws.onclose = () => fail('ws-closed', !opened);
    }

    try {
      ms = new MS();
    } catch (e) {
      fail('ms-ctor-failed', false);
      return null;
    }

    ms.addEventListener('sourceopen', () => {
      if (closed) return;
      if (objectUrl) {
        try { URL.revokeObjectURL(objectUrl); } catch (e) {}
        objectUrl = null;
      }
      startWs();
    }, { once: true });

    objectUrl = URL.createObjectURL(ms);
    video.src = objectUrl;

    return { destroy };
  }

  const api = {
    isSupported,
    attach,
    extractStreamName,
    buildSupportedCodecs,
    buildWsUrl,
    resetCooldown: () => { wsCooldownUntil = 0; }
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.cctvMse = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
