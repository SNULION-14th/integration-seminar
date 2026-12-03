/* XSS 실습 문자열 — 취약한 HTML 출력에 삽입할 때만 실행되는 예시입니다.
 * 1. <img src=x onerror="alert('echo hi~')">
 * 2. <img src=x onerror="document.addEventListener('keydown',e=>console.log(e.key))">
 * 로컬 실습용이며 실제 사용자 입력은 아래에서 textContent로만 출력합니다.
 */
const baseurl = `${window.location.protocol}//${window.location.hostname || "localhost"}:8000`;

function renderMessage(message) {
  const paragraph = document.createElement("p");
  paragraph.textContent = message;
  document.getElementById("result").replaceChildren(paragraph);
}

async function requestJson(path, options) {
  const response = await fetch(`${baseurl}${path}`, options);
  if (!response.ok) throw new Error(`요청 실패 (${response.status})`);
  return response.json();
}

async function addItem() {
  const formData = new FormData();
  formData.append("title", document.getElementById("title").value);
  formData.append("description", document.getElementById("desc").value);
  const fileInput = document.getElementById("image");
  if (fileInput.files.length > 0) formData.append("image", fileInput.files[0]);
  try {
    const data = await requestJson("/items/", {method: "POST", body: formData});
    renderResults([data]);
  } catch (error) {
    renderMessage(`등록 오류: ${error.message}`);
  }
}

async function searchItems() {
  const query = document.getElementById("query").value;
  try {
    const data = await requestJson(`/search/?query=${encodeURIComponent(query)}`);
    renderResults(data.results);
  } catch (error) {
    renderMessage(`검색 오류: ${error.message}`);
  }
}

async function getAllItems() {
  try {
    renderResults(await requestJson("/items/"));
  } catch (error) {
    renderMessage(`전체보기 오류: ${error.message}`);
  }
}

function formatDateTime(isoStr) {
  if (typeof isoStr !== "string") return "";
  const normalized = /(?:Z|[+-]\d{2}:\d{2})$/i.test(isoStr) ? isoStr : `${isoStr}Z`;
  const date = new Date(normalized);
  if (Number.isNaN(date.getTime())) return "";
  const pad = value => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth()+1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`;
}

function renderResults(items) {
  if (!Array.isArray(items) || items.length === 0) {
    renderMessage("결과가 없습니다.");
    return;
  }
  const fragment = document.createDocumentFragment();
  for (const item of items) {
    const card = document.createElement("div");
    card.className = "card";
    const title = document.createElement("h4");
    title.textContent = item.title ?? "";
    const description = document.createElement("p");
    description.textContent = item.description ?? "";
    card.append(title, description);
    // 업로드 파일명만 허용해 외부 URL, javascript:, 경로 이동을 차단합니다.
    if (typeof item.image_path === "string" && /^uploads\/[a-zA-Z0-9_-]+\.(png|jpe?g|gif|webp|avif)$/i.test(item.image_path)) {
      const image = document.createElement("img");
      image.src = `${baseurl}/${item.image_path}`;
      image.alt = "게시글 이미지";
      image.style.maxWidth = "100px";
      card.appendChild(image);
    }
    const timestamp = document.createElement("small");
    timestamp.textContent = formatDateTime(item.created_at);
    card.appendChild(timestamp);
    fragment.appendChild(card);
  }
  document.getElementById("result").replaceChildren(fragment);
}
