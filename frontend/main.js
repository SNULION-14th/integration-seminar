// XSS 공격 검색어
// 1. <img src=x onerror="alert('echo hi~')">
// 2. <img src=x onerror="document.addEventListener('keydown', e => console.log(e.key))">
//
//
// [보완 내용]
// - innerHTML 대신 createElement + textContent로 DOM을 만들어
//   사용자 입력이 항상 "텍스트"로만 취급되도록 변경 (HTML로 해석되지 않음)
// - 이미지 경로는 서버가 만든 "uploads/파일명" 형식만 허용하고 setAttribute로 지정
// - 에러 메시지도 textContent로 출력
// - inline style 대신 CSS 클래스 사용

// main.js
const baseurl = "http://localhost:8000";

// 서버가 저장하는 이미지 경로 형식: uploads/{uuid hex}{확장자}
const SAFE_IMAGE_PATH = /^uploads\/[A-Za-z0-9_-]+(\.[A-Za-z0-9]+)?$/;

function addItem() {
  const title = document.getElementById("title").value;
  const description = document.getElementById("desc").value;

  const formData = new FormData();

  formData.append("title", title);
  formData.append("description", description);

  const fileInput = document.getElementById("image");
  if (fileInput.files.length > 0) {
    formData.append("image", fileInput.files[0]);
  }

  fetch(`${baseurl}/items`, {
    method: "POST",
    body: formData,
  })
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((data) => {
      renderResults([data]);
    })
    .catch((err) => {
      renderError(err);
    });
}

function searchItems() {
  const query = document.getElementById("query").value;
  fetch(`${baseurl}/search?query=${encodeURIComponent(query)}`)
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((data) => {
      if (Array.isArray(data.results)) {
        renderResults(data.results);
      } else {
        renderResults([]);
      }
    })
    .catch((err) => {
      renderError(err);
    });
}

// [과제 2] MySQL에 저장된 전체 게시글을 최신순으로 받아와 결과 창에 표시
function listAllItems() {
  fetch(`${baseurl}/items/`)
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((data) => {
      renderResults(Array.isArray(data.results) ? data.results : []);
    })
    .catch((err) => {
      renderError(err);
    });
}

function formatDateTime(isoStr) {
  const isoWithZ = isoStr.endsWith("Z") ? isoStr : isoStr + "Z";
  const _datetime = new Date(isoWithZ);

  const year = _datetime.getFullYear();
  const month = String(_datetime.getMonth() + 1).padStart(2, "0");
  const date = String(_datetime.getDate()).padStart(2, "0");
  const hour = String(_datetime.getHours()).padStart(2, "0");
  const minute = String(_datetime.getMinutes()).padStart(2, "0");
  const second = String(_datetime.getSeconds()).padStart(2, "0");

  return `${year}-${month}-${date} ${hour}:${minute}:${second}`;
}

// 태그 이름과 텍스트로 요소를 만든다. 텍스트는 textContent로만 넣는다.
function createTextElement(tag, text, className) {
  const el = document.createElement(tag);
  el.textContent = text == null ? "" : String(text);
  if (className) el.className = className;
  return el;
}

function renderError(err) {
  const container = document.getElementById("result");
  container.replaceChildren(
    createTextElement("p", `Error: ${err && err.message ? err.message : err}`, "error")
  );
}

function createCard(item) {
  const card = document.createElement("div");
  card.className = "card";

  card.appendChild(createTextElement("h4", item.title));
  card.appendChild(createTextElement("p", item.description || ""));

  if (typeof item.image_path === "string" && SAFE_IMAGE_PATH.test(item.image_path)) {
    const img = document.createElement("img");
    img.setAttribute("src", `${baseurl}/${item.image_path}`);
    img.setAttribute("alt", "");
    card.appendChild(img);
    card.appendChild(document.createElement("br"));
  }

  card.appendChild(
    createTextElement(
      "small",
      item.created_at ? formatDateTime(String(item.created_at)) : ""
    )
  );

  return card;
}

function renderResults(items) {
  const container = document.getElementById("result");
  if (!items || items.length === 0) {
    container.replaceChildren(createTextElement("p", "결과가 없습니다."));
    return;
  }
  container.replaceChildren(...items.map(createCard));
}
