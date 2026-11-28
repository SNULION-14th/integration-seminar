const baseurl = `${window.location.protocol}//${window.location.hostname || "localhost"}:8000`;
const resultContainer = document.getElementById("result");
const statusMessage = document.getElementById("status");

function setStatus(message) {
  statusMessage.textContent = message;
}

function renderMessage(message) {
  resultContainer.replaceChildren();
  const paragraph = document.createElement("p");
  paragraph.textContent = message;
  resultContainer.appendChild(paragraph);
}

async function addItem() {
  const title = document.getElementById("title").value.trim();
  const description = document.getElementById("desc").value.trim();
  const fileInput = document.getElementById("image");
  if (!title) {
    setStatus("제목을 입력해 주세요.");
    return;
  }

  const formData = new FormData();
  formData.append("title", title);
  formData.append("description", description);
  if (fileInput.files.length > 0) {
    formData.append("image", fileInput.files[0]);
  }

  try {
    const response = await fetch(`${baseurl}/items/`, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      throw new Error(`게시글 등록에 실패했습니다. (${response.status})`);
    }
    await response.json();
    document.getElementById("title").value = "";
    document.getElementById("desc").value = "";
    fileInput.value = "";
    await getAllItems();
    setStatus("게시글을 등록했습니다.");
  } catch (error) {
    setStatus(error.message || "서버에 연결할 수 없습니다.");
  }
}

async function searchItems() {
  const query = document.getElementById("query").value.trim();
  if (!query) {
    setStatus("검색어를 입력해 주세요.");
    return;
  }

  try {
    const response = await fetch(
      `${baseurl}/search/?query=${encodeURIComponent(query)}`
    );
    if (!response.ok) {
      throw new Error(`검색에 실패했습니다. (${response.status})`);
    }
    const data = await response.json();
    renderResults(data.results);
    setStatus(`검색 결과 ${data.results.length}개`);
  } catch (error) {
    renderMessage("검색 요청에 실패했습니다.");
    setStatus(error.message || "서버에 연결할 수 없습니다.");
  }
}

async function getAllItems() {
  try {
    const response = await fetch(`${baseurl}/items/`);
    if (!response.ok) {
      throw new Error(`게시글 조회에 실패했습니다. (${response.status})`);
    }
    const items = await response.json();
    renderResults(items);
    setStatus(`전체 게시글 ${items.length}개`);
  } catch (error) {
    renderMessage("게시글을 불러오지 못했습니다.");
    setStatus(error.message || "서버에 연결할 수 없습니다.");
  }
}

function formatDateTime(isoStr) {
  const normalized = isoStr.endsWith("Z") ? isoStr : `${isoStr}Z`;
  const date = new Date(normalized);
  if (Number.isNaN(date.getTime())) return isoStr;

  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  const hour = String(date.getHours()).padStart(2, "0");
  const minute = String(date.getMinutes()).padStart(2, "0");
  const second = String(date.getSeconds()).padStart(2, "0");
  return `${year}-${month}-${day} ${hour}:${minute}:${second}`;
}

function renderResults(items) {
  resultContainer.replaceChildren();
  if (!Array.isArray(items) || items.length === 0) {
    renderMessage("결과가 없습니다.");
    return;
  }

  for (const item of items) {
    const card = document.createElement("div");
    card.className = "card";

    const title = document.createElement("h4");
    title.textContent = item.title ?? "제목 없음";
    card.appendChild(title);

    const description = document.createElement("p");
    description.textContent = item.description ?? "";
    card.appendChild(description);

    if (typeof item.image_path === "string") {
      const imagePath = item.image_path.replace(/^\/+/, "");
      if (imagePath.startsWith("uploads/")) {
        const image = document.createElement("img");
        image.src = `${baseurl}/${imagePath}`;
        image.alt = item.title ? `${item.title} 이미지` : "게시글 이미지";
        image.loading = "lazy";
        card.appendChild(image);
      }
    }

    const timestamp = document.createElement("small");
    timestamp.textContent = item.created_at ? formatDateTime(item.created_at) : "";
    card.appendChild(timestamp);
    resultContainer.appendChild(card);
  }
}

document.getElementById("add-item-button").addEventListener("click", addItem);
document.getElementById("search-button").addEventListener("click", searchItems);
document.getElementById("all-items-button").addEventListener("click", getAllItems);

getAllItems();
