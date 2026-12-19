(function () {
  "use strict";

  const index = window.OPENCODE_TEXT_CONFIRMATIONS_INDEX || [];
  const records = window.OPENCODE_TEXT_CONFIRMATIONS || {};
  const search = document.getElementById("confirmation-search");
  const select = document.getElementById("confirmation-question");
  const count = document.getElementById("confirmation-count");
  const error = document.getElementById("confirmation-error");
  const empty = document.getElementById("confirmation-empty");
  const article = document.getElementById("confirmation-article");
  const title = document.getElementById("confirmation-record-title");
  const sourcePage = document.getElementById("confirmation-source-page");
  const diagramLink = document.getElementById("confirmation-diagram-link");
  const diagramSection = document.getElementById("confirmation-diagram-section");
  const diagramFrame = document.getElementById("confirmation-diagram-frame");
  const opencodeDiagramLink = document.getElementById(
    "confirmation-opencode-diagram-link"
  );
  const content = document.getElementById("confirmation-content");

  function appendInline(parent, text) {
    const pattern =
      /\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)|https?:\/\/[^\s|)]+|`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*/g;
    let offset = 0;
    let match;
    while ((match = pattern.exec(text))) {
      parent.append(document.createTextNode(text.slice(offset, match.index)));
      const token = match[0];
      if (token.startsWith("[") && match[2]) {
        const link = document.createElement("a");
        link.textContent = match[1];
        link.href = match[2];
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        parent.append(link);
      } else if (token.startsWith("http://") || token.startsWith("https://")) {
        const punctuation = token.match(/[.,;:，。；：]+$/);
        const url = punctuation ? token.slice(0, -punctuation[0].length) : token;
        const link = document.createElement("a");
        link.textContent = url;
        link.href = url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        parent.append(link);
        if (punctuation) parent.append(document.createTextNode(punctuation[0]));
      } else {
        const node = document.createElement(
          token.startsWith("**") ? "strong" : token.startsWith("`") ? "code" : "em"
        );
        node.textContent = token.startsWith("**")
          ? token.slice(2, -2)
          : token.startsWith("`")
            ? token.slice(1, -1)
            : token.slice(1, -1);
        parent.append(node);
      }
      offset = pattern.lastIndex;
    }
    parent.append(document.createTextNode(text.slice(offset)));
  }

  function isTableSeparator(line) {
    return /^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$/.test(line);
  }

  function tableCells(line) {
    return line
      .trim()
      .replace(/^\|/, "")
      .replace(/\|$/, "")
      .split("|")
      .map((cell) => cell.trim());
  }

  function appendTable(lines, start, parent) {
    const wrapper = document.createElement("div");
    wrapper.className = "confirmation-table-wrap";
    const table = document.createElement("table");
    table.className = "confirmation-table";
    const head = document.createElement("thead");
    const headerRow = document.createElement("tr");
    tableCells(lines[start]).forEach((value) => {
      const cell = document.createElement("th");
      appendInline(cell, value);
      headerRow.append(cell);
    });
    head.append(headerRow);
    table.append(head);

    const body = document.createElement("tbody");
    let next = start + 2;
    while (next < lines.length && lines[next].trim().startsWith("|")) {
      const row = document.createElement("tr");
      tableCells(lines[next]).forEach((value) => {
        const cell = document.createElement("td");
        appendInline(cell, value);
        row.append(cell);
      });
      body.append(row);
      next += 1;
    }
    table.append(body);
    wrapper.append(table);
    parent.append(wrapper);
    return next;
  }

  function renderMarkdown(markdown, parent) {
    const lines = markdown.split(/\r?\n/);
    let index = 0;
    while (index < lines.length) {
      const line = lines[index].trim();
      if (!line) {
        index += 1;
        continue;
      }
      if (
        line.startsWith("|") &&
        index + 1 < lines.length &&
        isTableSeparator(lines[index + 1].trim())
      ) {
        index = appendTable(lines, index, parent);
        continue;
      }

      const heading = line.match(/^(#{1,4})\s+(.+)$/);
      if (heading) {
        const node = document.createElement(`h${heading[1].length + 1}`);
        appendInline(node, heading[2]);
        parent.append(node);
        index += 1;
        continue;
      }
      if (/^(---+|\*\*\*+)$/.test(line)) {
        parent.append(document.createElement("hr"));
        index += 1;
        continue;
      }
      if (/^>\s?/.test(line)) {
        const quote = document.createElement("blockquote");
        while (index < lines.length && /^>\s?/.test(lines[index].trim())) {
          const paragraph = document.createElement("p");
          appendInline(paragraph, lines[index].trim().replace(/^>\s?/, ""));
          quote.append(paragraph);
          index += 1;
        }
        parent.append(quote);
        continue;
      }

      const listMatch = line.match(/^(-|\*|\d+[.)])\s+(.+)$/);
      if (listMatch) {
        const ordered = /^\d/.test(listMatch[1]);
        const list = document.createElement(ordered ? "ol" : "ul");
        while (index < lines.length) {
          const itemMatch = lines[index].trim().match(/^(-|\*|\d+[.)])\s+(.+)$/);
          if (!itemMatch || /^\d/.test(itemMatch[1]) !== ordered) break;
          const item = document.createElement("li");
          appendInline(item, itemMatch[2]);
          list.append(item);
          index += 1;
        }
        parent.append(list);
        continue;
      }

      const paragraphLines = [line];
      index += 1;
      while (index < lines.length && lines[index].trim()) {
        const next = lines[index].trim();
        if (
          /^(#{1,4}\s|(-|\*|\d+[.)])\s+|>\s?)/.test(next) ||
          (next.startsWith("|") &&
            index + 1 < lines.length &&
            isTableSeparator(lines[index + 1].trim()))
        ) {
          break;
        }
        paragraphLines.push(next);
        index += 1;
      }
      const paragraph = document.createElement("p");
      appendInline(paragraph, paragraphLines.join(" "));
      parent.append(paragraph);
    }
  }

  function renderSelected(id) {
    const record = records[id];
    if (!record) {
      article.hidden = true;
      error.hidden = false;
      error.textContent = "找不到這題的 OpenCode 文字確認資料。";
      return;
    }
    error.hidden = true;
    title.textContent = record.label;
    sourcePage.textContent = record.source_page
      ? `題目來源：考卷 PDF 第 ${record.source_page} 頁`
      : "題目來源：同題組考卷 PDF";
    const diagramPath =
      window.ANTIGRAVITY_DIAGRAMS &&
      window.ANTIGRAVITY_DIAGRAMS[id];
    if (diagramPath) {
      diagramLink.href = new URL(`../${diagramPath}`, document.baseURI).href;
      diagramLink.hidden = false;
    } else {
      diagramLink.removeAttribute("href");
      diagramLink.hidden = true;
    }

    const opencodeDiagramPath =
      window.OPENCODE_DIAGRAMS && window.OPENCODE_DIAGRAMS[id];
    if (opencodeDiagramPath && diagramSection && diagramFrame && opencodeDiagramLink) {
      const diagramUrl = new URL(
        `../${opencodeDiagramPath
          .split("/")
          .map((part) => encodeURIComponent(part))
          .join("/")}`,
        document.baseURI
      ).href;
      diagramFrame.src = diagramUrl;
      opencodeDiagramLink.href = diagramUrl;
      diagramSection.hidden = false;
    } else if (diagramSection && diagramFrame && opencodeDiagramLink) {
      diagramFrame.removeAttribute("src");
      opencodeDiagramLink.removeAttribute("href");
      diagramSection.hidden = true;
    }

    content.replaceChildren();
    renderMarkdown(record.markdown, content);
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

  if (!index.length || !Object.keys(records).length) {
    error.hidden = false;
    error.textContent = "文字確認資料載入失敗，請重新整理頁面。";
    return;
  }

  const requestedId = new URLSearchParams(window.location.search).get("id");
  updateOptions(index.some((item) => item.id === requestedId) ? requestedId : index[0].id);
  search.addEventListener("input", () => updateOptions(select.value));
  select.addEventListener("change", () => renderSelected(select.value));
})();
