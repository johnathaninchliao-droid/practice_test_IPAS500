(function () {
  "use strict";

  const merged = window.OPENCODE_MERGED || {};
  const error = document.getElementById("confirmation-error");
  const article = document.getElementById("confirmation-article");
  const diagramSection = document.getElementById("confirmation-diagram-section");
  const diagramFrame = document.getElementById("confirmation-diagram-frame");

  function assetUrl(path) {
    const encoded = path
      .split("/")
      .map((part) => encodeURIComponent(part))
      .join("/");
    return new URL(`../${encoded}`, document.baseURI).href;
  }

  function showError(message) {
    diagramFrame.removeAttribute("src");
    diagramFrame.style.height = "";
    diagramSection.hidden = true;
    article.hidden = true;
    error.hidden = false;
    error.textContent = message;
  }

  window.addEventListener("message", (event) => {
    const data = event.data;
    if (!data || data.type !== "opencode-merged-height") return;
    if (event.source !== diagramFrame.contentWindow) return;
    const height = Number(data.height);
    if (!Number.isFinite(height) || height <= 0) return;
    diagramFrame.style.height = `${Math.max(600, Math.ceil(height) + 8)}px`;
  });

  const requestedId = new URLSearchParams(window.location.search).get("id");
  if (!requestedId) {
    showError("請從題目的解題區按鈕開啟對應的 opencode(scikit learn) 解題。");
    return;
  }
  if (!Object.keys(merged).length) {
    showError("opencode(scikit learn) 解題資料載入失敗，請重新整理頁面。");
    return;
  }
  const mergedPath = merged[requestedId];
  if (!mergedPath) {
    showError("找不到這題的 opencode(scikit learn) 解題資料。");
    return;
  }

  const url = new URL(assetUrl(mergedPath));
  url.searchParams.set("v", "20261220a");
  error.hidden = true;
  diagramFrame.src = url.href;
  diagramSection.hidden = false;
  article.hidden = false;
})();
