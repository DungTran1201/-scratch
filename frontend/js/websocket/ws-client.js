/**
 * Dedicated WebSocket client with exponential reconnect, event_id deduplication,
 * sequence ordering guard, and automatic REST polling fallback.
 */
export class RealtimeClient {
  constructor({ onEvent, onFallbackPoll, onStatusChange } = {}) {
    this.onEvent = onEvent || (() => {});
    this.onFallbackPoll = onFallbackPoll || (() => {});
    this.onStatusChange = onStatusChange || (() => {});
    this.ws = null;
    this.closedManually = false;
    this.retryCount = 0;
    this.seenIds = new Set();
    this.lastSeq = 0;
    this.pollTimer = null;
    this.reconnectTimer = null;
  }

  _buildUrl() {
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${proto}//${window.location.host}/ws/events`;
  }

  start() {
    this.closedManually = false;
    this._connect();
  }

  stop() {
    this.closedManually = true;
    clearTimeout(this.reconnectTimer);
    clearInterval(this.pollTimer);
    this.pollTimer = null;
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  _startFallbackPolling() {
    if (this.pollTimer) return;
    this.pollTimer = setInterval(() => {
      try {
        this.onFallbackPoll();
      } catch (_) {
        // Ignore poll handler errors; next tick retries.
      }
    }, 3000);
  }

  _stopFallbackPolling() {
    if (this.pollTimer) {
      clearInterval(this.pollTimer);
      this.pollTimer = null;
    }
  }

  _connect() {
    if (this.closedManually) return;
    try {
      const ws = new WebSocket(this._buildUrl());
      this.ws = ws;

      ws.addEventListener("open", () => {
        this.retryCount = 0;
        this._stopFallbackPolling();
        this.onStatusChange("connected");
      });

      ws.addEventListener("message", (evt) => {
        let msg;
        try {
          msg = JSON.parse(evt.data);
        } catch (_) {
          return;
        }
        if (msg.event_id && this.seenIds.has(msg.event_id)) return;
        if (msg.event_id) {
          this.seenIds.add(msg.event_id);
          if (this.seenIds.size > 500) {
            const first = this.seenIds.values().next().value;
            this.seenIds.delete(first);
          }
        }
        if (typeof msg.seq === "number" && msg.seq < this.lastSeq) return;
        if (typeof msg.seq === "number") this.lastSeq = msg.seq;
        this.onEvent(msg);
      });

      ws.addEventListener("close", () => {
        if (this.closedManually) return;
        this.onStatusChange("reconnecting");
        this._startFallbackPolling();
        const delay = Math.min(15000, 1000 * Math.pow(2, this.retryCount++));
        this.reconnectTimer = setTimeout(() => this._connect(), delay);
      });

      ws.addEventListener("error", () => {
        this.onStatusChange("offline");
        this._startFallbackPolling();
      });
    } catch (_) {
      this.onStatusChange("offline");
      this._startFallbackPolling();
    }
  }
}
