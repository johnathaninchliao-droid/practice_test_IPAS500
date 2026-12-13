(function () {
  "use strict";

  const diagrams = window.ANTIGRAVITY_DIAGRAMS;
  const groupsElement = document.getElementById("diagram-groups");
  const countElement = document.getElementById("diagram-count");
  const errorElement = document.getElementById("diagram-error");

  function showError(message) {
    groupsElement.replaceChildren();
    countElement.textContent = "";
    errorElement.textContent = message;
    errorElement.hidden = false;
  }

  if (!diagrams || typeof diagrams !== "object") {
    showError("Antigravity 圖解索引載入失敗，請重新整理頁面或回報問題。");
    return;
  }

  const entries = Object.entries(diagrams);
  if (entries.length === 0) {
    showError("目前索引中沒有可瀏覽的 Antigravity 圖解。");
    return;
  }

  const groups = new Map();
  for (const [questionId, diagramPath] of entries) {
    const match = questionId.match(/^(.+\.pdf)#q([1-9]\d*)$/);
    if (!match || typeof diagramPath !== "string") {
      showError(`Antigravity 圖解索引資料格式錯誤：${questionId}`);
      return;
    }

    const [, filename, questionNumber] = match;
    const exam = filename.match(
      /^(\d{3})年第4-(\d+)次初級AI應用規劃師_(第一科|第二科)/
    );
    const label = exam
      ? `${exam[1]} 年第 4-${exam[2]} 次｜${exam[3]}`
      : filename;
    if (!groups.has(filename)) {
      groups.set(filename, { label, diagrams: [] });
    }
    groups.get(filename).diagrams.push({
      number: Number(questionNumber),
      path: diagramPath,
    });
  }

  countElement.textContent = `共 ${entries.length} 份圖解，依考試題組整理。`;
  for (const group of groups.values()) {
    const section = document.createElement("section");
    section.className = "diagram-group";
    const heading = document.createElement("h2");
    heading.textContent = group.label;
    const list = document.createElement("ul");
    list.className = "diagram-links";

    group.diagrams
      .sort((left, right) => left.number - right.number)
      .forEach((diagram) => {
        const item = document.createElement("li");
        const link = document.createElement("a");
        const encodedPath = diagram.path
          .split("/")
          .map((part) => encodeURIComponent(part))
          .join("/");
        link.href = new URL(`../${encodedPath}`, document.baseURI).href;
        link.target = "_blank";
        link.rel = "noopener";
        link.textContent = `第 ${diagram.number} 題 ↗`;
        item.append(link);
        list.append(item);
      });

    section.append(heading, list);
    groupsElement.append(section);
  }
})();
