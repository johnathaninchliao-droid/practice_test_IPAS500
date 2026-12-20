(function () {
  "use strict";

  const index = window.OPENCODE_TEXT_CONFIRMATIONS_INDEX || [];
  const merged = window.OPENCODE_MERGED || {};
  const search = document.getElementById("confirmation-search");
  const select = document.getElementById("confirmation-question");
  const count = document.getElementById("confirmation-count");
  const error = document.getElementById("confirmation-error");
  const empty = document.getElementById("confirmation-empty");
  const article = document.getElementById("confirmation-article");
  const diagramSection = document.getElementById("confirmation-diagram-section");
  const diagramFrame = document.getElementById("confirmation-diagram-frame");

  const byId = new Map(index.map((item) => [item.id, item]));

  function assetUrl(path) {
    const encoded = path
      .split("/")
      .map((part) => encodeURIComponent(part))
      .join("/");
    return new URL(`../${encoded}`, document.baseURI).href;
  }

  function renderSelected(id) {
    if (!byId.has(id)) {
      article.hidden = true;
      error.hidden = false;
      error.textContent = "找不到這題的 OpenCode 解題資料。";
      return;
    }
    const mergedPath = merged[id];
    if (!mergedPath) {
      diagramFrame.removeAttribute("src");
      diagramFrame.style.height = "";
      article.hidden = true;
      error.hidden = false;
      error.textContent = "找不到這題的 OpenCode 解題頁面。";
      return;
    }
    error.hidden = true;
    const url = new URL(assetUrl(mergedPath));
    url.searchParams.set("v", "20261220a");
    diagramFrame.src = url.href;
    diagramSection.hidden = false;
    article.hidden = false;
  }

  function updateOptions(selectedId) {
    const term = search.value.trim().toLocaleLowerCase();
    const filtered = index.filter((item) =>
      item.label.toLocaleLowerCase().includes(term)
    );
    select.replaceChildren();
    filtered.forEach((item) => {
      const option = document.createElement("option");
      option.value = item.id;
      option.textContent = item.label;
      select.append(option);
    });
    count.textContent = `${filtered.length} / ${index.length} 題`;

    if (filtered.length === 0) {
      article.hidden = true;
      empty.hidden = false;
      return;
    }
    empty.hidden = true;
    const nextId = filtered.some((item) => item.id === selectedId)
      ? selectedId
      : filtered[0].id;
    select.value = nextId;
    renderSelected(nextId);
  }

  window.addEventListener("message", (event) => {
    const data = event.data;
    if (!data || data.type !== "opencode-merged-height") return;
    if (event.source !== diagramFrame.contentWindow) return;
    const height = Number(data.height);
    if (!Number.isFinite(height) || height <= 0) return;
    diagramFrame.style.height = `${Math.max(600, Math.ceil(height) + 8)}px`;
  });

  if (!index.length || !Object.keys(merged).length) {
    error.hidden = false;
    error.textContent = "OpenCode 解題資料載入失敗，請重新整理頁面。";
    return;
  }

  const requestedId = new URLSearchParams(window.location.search).get("id");
  updateOptions(byId.has(requestedId) ? requestedId : index[0].id);
  search.addEventListener("input", () => updateOptions(select.value));
  select.addEventListener("change", () => renderSelected(select.value));
})();
