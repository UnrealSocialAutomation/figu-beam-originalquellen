const form = document.querySelector("#draft-form");
const sourceSelect = document.querySelector("#draft-source");
const otherOption = sourceSelect.querySelector('[value="other"]');
const customSource = document.querySelector("#custom-source");
const customTitle = document.querySelector("#draft-title-input");
const customUrl = document.querySelector("#draft-url");
const reference = document.querySelector("#draft-reference");
const quote = document.querySelector("#draft-text");
const statusMessage = document.querySelector("#draft-status");
const sources = new Map();

function updateSourceFields() {
  const isCustom = sourceSelect.value === "other";
  customSource.hidden = !isCustom;
  customTitle.disabled = !isCustom;
  customUrl.disabled = !isCustom;
}

for (const article of document.querySelectorAll(".source-entry")) {
  const title = article.querySelector("h2").textContent.trim();
  const url = article.querySelector("[data-original]").href;
  sources.set(article.id, { title, url });
  sourceSelect.insertBefore(new Option(title, article.id), otherOption);
  article.querySelector("[data-pick]").addEventListener("click", () => {
    sourceSelect.value = article.id;
    updateSourceFields();
  });
}

sourceSelect.addEventListener("change", updateSourceFields);
form.addEventListener("submit", (event) => {
  event.preventDefault();
  statusMessage.textContent = "";
  const source = sources.get(sourceSelect.value) || {
    title: customTitle.value.trim(),
    url: customUrl.value.trim(),
  };
  const citation = reference.value.trim();
  const passage = quote.value.trim();
  if (!source.title || !source.url || !citation || !passage) {
    statusMessage.textContent = "Enter the source, reference and quote before downloading.";
    return;
  }

  const draft = [
    "Quote draft for editorial review",
    "",
    `Title: ${source.title}`,
    `Original source: ${source.url}`,
    `Page or section: ${citation}`,
    "",
    passage,
    "",
    "Review attribution and reuse permission before adding this quote to the local workbook.",
  ].join("\n");

  const file = new Blob([draft], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(file);
  const download = document.createElement("a");
  download.href = url;
  download.download = "quote-draft.txt";
  document.body.append(download);
  download.click();
  download.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  statusMessage.textContent = "Your quote draft is ready to download.";
});

updateSourceFields();
form.hidden = false;
