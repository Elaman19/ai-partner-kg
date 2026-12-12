(function () {
  "use strict";

  var ERROR_MARKER = "[[error]]";

  // Читает текстовый поток с сервера и отдаёт текст по мере поступления.
  async function streamPost(url, csrf, body, onText) {
    var response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: JSON.stringify(body || {}),
      credentials: "same-origin",
    });
    if (!response.ok) {
      var data = {};
      try { data = await response.json(); } catch (e) { /* не JSON */ }
      var err = new Error(data.error || "http_" + response.status);
      err.userMessage = data.message;
      throw err;
    }
    var reader = response.body.getReader();
    var decoder = new TextDecoder();
    var full = "";
    while (true) {
      var chunk = await reader.read();
      if (chunk.done) break;
      full += decoder.decode(chunk.value, { stream: true });
      var markerAt = full.indexOf(ERROR_MARKER);
      if (markerAt === -1) {
        onText(full);
      } else {
        onText(full.slice(0, markerAt));
        var e = new Error("ai_error");
        e.userMessage = full.slice(markerAt + ERROR_MARKER.length);
        e.partial = full.slice(0, markerAt);
        throw e;
      }
    }
    full += decoder.decode();
    onText(full);
    return full;
  }

  function uuid() {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, function (c) {
      var r = (Math.random() * 16) | 0;
      return (c === "x" ? r : (r & 0x3) | 0x8).toString(16);
    });
  }

  // ---------- Демо-чат ----------
  function initChat(root) {
    var log = root.querySelector("[data-chat-log]");
    var form = root.querySelector("[data-chat-form]");
    var input = root.querySelector("[data-chat-input]");
    var examplesBox = root.querySelector("[data-chat-examples]");
    var tabs = root.querySelectorAll("[data-scenario-tab]");
    var state = { scenario: null, messages: [], busy: false, conversationId: uuid() };

    function addBubble(role, text) {
      var el = document.createElement("div");
      el.className = "bubble " + (role === "user" ? "bubble--in" : "bubble--out");
      el.textContent = text;
      log.appendChild(el);
      log.scrollTop = log.scrollHeight;
      return el;
    }

    function setScenario(slug) {
      var tpl = root.querySelector('template[data-scenario="' + slug + '"]');
      if (!tpl) return;
      state.scenario = slug;
      state.messages = [];
      state.conversationId = uuid();
      log.innerHTML = "";
      root.querySelector("[data-chat-business]").textContent = tpl.dataset.business;
      root.querySelector("[data-chat-icon]").textContent = tpl.dataset.icon;
      addBubble("assistant", tpl.dataset.greeting);
      examplesBox.innerHTML = "";
      examplesBox.appendChild(tpl.content.cloneNode(true));
      tabs.forEach(function (t) { t.classList.toggle("is-active", t.dataset.scenarioTab === slug); });
    }

    async function send(text) {
      text = (text || "").trim();
      if (!text || state.busy) return;
      state.busy = true;
      input.value = "";
      root.classList.add("is-busy");
      state.messages.push({ role: "user", content: text });
      addBubble("user", text);
      var bubble = addBubble("assistant", "");
      bubble.classList.add("is-typing");
      try {
        var reply = await streamPost(root.dataset.url, root.dataset.csrf, {
          scenario: state.scenario,
          messages: state.messages,
          conversation_id: state.conversationId,
        }, function (t) {
          if (t) bubble.classList.remove("is-typing");
          bubble.textContent = t;
          log.scrollTop = log.scrollHeight;
        });
        state.messages.push({ role: "assistant", content: reply });
      } catch (e) {
        state.messages.pop(); // убираем вопрос без ответа, чтобы история осталась корректной
        bubble.classList.remove("is-typing");
        bubble.classList.add("bubble--error");
        bubble.textContent = e.userMessage || (e.message === "limit" ? root.dataset.limit : root.dataset.error);
      } finally {
        // Держим историю в пределах лимита сервера (20 сообщений), удаляя старые пары.
        while (state.messages.length > 18) state.messages.splice(0, 2);
        state.busy = false;
        root.classList.remove("is-busy");
        input.focus();
      }
    }

    form.addEventListener("submit", function (ev) { ev.preventDefault(); send(input.value); });
    examplesBox.addEventListener("click", function (ev) {
      var btn = ev.target.closest("[data-example]");
      if (btn) send(btn.textContent);
    });
    tabs.forEach(function (t) {
      t.addEventListener("click", function () { if (!state.busy) setScenario(t.dataset.scenarioTab); });
    });
    root.querySelector("[data-chat-reset]").addEventListener("click", function () {
      if (!state.busy) setScenario(state.scenario);
    });

    var first = root.querySelector("template[data-scenario]");
    if (first) setScenario(first.dataset.scenario);
  }

  // ---------- AI-план на странице результата аудита ----------
  function initPlan(root) {
    var textEl = root.querySelector("[data-ai-plan-text]");
    var loading = root.querySelector("[data-ai-plan-loading]");
    streamPost(root.dataset.url, root.dataset.csrf, {}, function (t) {
      if (t) loading.hidden = true;
      textEl.textContent = t;
    }).catch(function (e) {
      loading.hidden = true;
      textEl.classList.add("is-error");
      textEl.textContent = e.userMessage || root.dataset.error;
    });
  }

  // ---------- UTM-метки в формы заявок ----------
  function initUtm() {
    var params = new URLSearchParams(location.search);
    var keys = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];
    keys.forEach(function (k) {
      if (params.get(k)) sessionStorage.setItem(k, params.get(k));
    });
    document.querySelectorAll("form[data-utm]").forEach(function (f) {
      keys.forEach(function (k) {
        var v = sessionStorage.getItem(k);
        if (!v) return;
        var input = document.createElement("input");
        input.type = "hidden";
        input.name = k;
        input.value = v;
        f.appendChild(input);
      });
    });
  }

  // Закрывать мобильное меню при переходе по якорю
  function initNav() {
    var toggle = document.getElementById("nav-toggle");
    document.querySelectorAll(".nav a").forEach(function (a) {
      a.addEventListener("click", function () { if (toggle) toggle.checked = false; });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-chat]").forEach(initChat);
    document.querySelectorAll("[data-ai-plan]").forEach(initPlan);
    initUtm();
    initNav();
  });
})();
