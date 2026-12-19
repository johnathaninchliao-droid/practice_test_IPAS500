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
  const title = document.getElementById("confirmation-record-title");
  const sourcePage = document.getElementById("confirmation-source-page");
  const diagramLink = document.getElementById("confirmation-diagram-link");
  const mergedOpenLink = document.getElementById("confirmation-merged-open-link");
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
    const record = byId.get(id);
    if (!record) {
      article.hidden = true;
      error.hidden = false;
      error.textContent = "找不到這題的 OpenCode 合併詳解資料。";
      return;
    }
    error.hidden = true;
    title.textContent = record.label;
    sourcePage.textContent = record.source_page
      ? `題目來源：考卷 PDF 第 ${record.source_page} 頁`
      : "題目來源：同題組考卷 PDF";

    const diagramPath =
      window.ANTIGRAVITY_DIAGRAMS && window.ANTIGRAVITY_DIAGRAMS[id];
    if (diagramPath) {
      diagramLink.href = assetUrl(diagramPath);
      diagramLink.hidden = false;
    } else {
      diagramLink.removeAttribute("href");
      diagramLink.hidden = true;
    }

    const mergedPath = merged[id];
    if (!mergedPath) {
      diagramFrame.removeAttribute("src");
      diagramFrame.style.height = "";
      if (mergedOpenLink) {
        mergedOpenLink.removeAttribute("href");
        mergedOpenLink.hidden = true;
      }
      diagramSection.hidden = true;
      error.hidden = false;
      error.textContent = "找不到這題的 OpenCode 合併詳解頁面。";
      article.hidden = false;
      return;
    }
    const url = assetUrl(mergedPath);
    diagramFrame.src = url;
    if (mergedOpenLink) {
      mergedOpenLink.href = url;
      mergedOpenLink.hidden = false;
    }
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
    error.textContent = "OpenCode 合併詳解資料載入失敗，請重新整理頁面。";
    return;
  }

  const requestedId = new URLSearchParams(window.location.search).get("id");
  updateOptions(byId.has(requestedId) ? requestedId : index[0].id);
  search.addEventListener("input", () => updateOptions(select.value));
  select.addEventListener("change", () => renderSelected(select.value));
})();
