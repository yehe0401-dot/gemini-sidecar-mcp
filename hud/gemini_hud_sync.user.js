// ==UserScript==
// @name         Gemini Sidecar HUD Live Sync (Optional)
// @namespace    http://127.0.0.1:19527/
// @version      1.2
// @description  Optional companion userscript for gemini-sidecar-mcp TaskHUD: pushes instant running/auth/success/failed states to 127.0.0.1:19527/status.
// @match        https://gemini.google.com/*
// @match        https://aistudio.google.com/*
// @grant        GM_xmlhttpRequest
// @connect      127.0.0.1
// @connect      localhost
// ==/UserScript==

(function () {
  'use strict';

  const HUD_URL = 'http://127.0.0.1:19527/status';
  let lastState = '';
  let lastMsg = '';
  let wasRunning = false;
  let idleSince = 0;

  function getChatTitle() {
    const raw = (document.title || 'Gemini').trim();
    const cleaned = raw
      .replace(/\s*-\s*Google Gemini.*$/i, '')
      .replace(/^Google Gemini\s*-\s*/i, '')
      .trim();
    return cleaned || 'Gemini Chat';
  }

  function pushStatus(state, msg) {
    if (state === lastState && msg === lastMsg) return;
    lastState = state;
    lastMsg = msg;

    const name = getChatTitle();
    const url = `${HUD_URL}?name=${encodeURIComponent(name)}&state=${encodeURIComponent(state)}&msg=${encodeURIComponent(msg)}`;
    if (typeof GM_xmlhttpRequest === 'function') {
      GM_xmlhttpRequest({ method: 'GET', url });
    } else {
      fetch(url, { mode: 'no-cors' }).catch(() => {});
    }
  }

  function isVisible(el) {
    return !!(el && (el.offsetParent !== null || el.getClientRects().length > 0));
  }

  function markRunning(msg) {
    wasRunning = true;
    idleSince = 0;
    pushStatus('running', msg || 'Executing...');
  }

  document.addEventListener('click', (e) => {
    const btn = e.target && e.target.closest('button, [role="button"]');
    if (!btn) return;
    const label = (btn.getAttribute('aria-label') || btn.innerText || '').trim();
    if (/^(发送|Send|Submit)$/i.test(label)) {
      markRunning('Prompt sent...');
    }
  }, true);

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
      const active = document.activeElement;
      if (active && (active.tagName === 'TEXTAREA' || active.isContentEditable)) {
        markRunning('Prompt sent...');
      }
    }
  }, true);

  function detectConversationState() {
    const buttons = Array.from(document.querySelectorAll('button, [role="button"]')).filter(isVisible);

    const authBtn = buttons.find((el) => {
      if (el.disabled || el.getAttribute('aria-disabled') === 'true') return false;
      const t = (el.innerText || el.getAttribute('aria-label') || '').trim();
      return /^(始终允许|允许一次|允许|授权|确认执行|Allow|Always allow|Approve|Authorize|Grant)$/i.test(t);
    });
    if (authBtn) {
      wasRunning = true;
      idleSince = 0;
      pushStatus('auth', 'Waiting for approval');
      return;
    }

    const stopBtn = buttons.find((el) => {
      const label = (el.getAttribute('aria-label') || el.innerText || '').trim();
      return /停止生成|停止回答|Stop generating|Stop response|^Stop$/i.test(label);
    });
    if (stopBtn) {
      markRunning('Generating & calling MCP tools...');
      return;
    }

    if (wasRunning) {
      if (!idleSince) {
        idleSince = Date.now();
        return;
      }
      if (Date.now() - idleSince < 2200) {
        return;
      }

      const bodyText = document.body ? document.body.innerText : '';
      const tailText = bodyText.slice(-1500);
      const hasError =
        tailText.includes('Connection lost. Please check your MCP server connection.') ||
        tailText.includes('Something went wrong') ||
        tailText.includes('出了点问题') ||
        tailText.includes('INTERNAL_ERROR');

      wasRunning = false;
      idleSince = 0;
      if (hasError) {
        pushStatus('failed', 'MCP or conversation error');
      } else {
        pushStatus('success', 'Task completed');
      }
    }
  }

  setInterval(detectConversationState, 500);
})();
