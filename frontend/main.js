const baseurl = `${window.location.protocol}//${window.location.hostname}:8000`;

async function addItem() {
  const title = document.getElementById("title").value.trim();
  const description = document.getElementById("desc").value;
  const result = document.getElementById("result");

  if (!title) {
    showError("제목을 입력해 주세요.");
    return;
  }

  const formData = new FormData();
  formData.append("title", title);
  formData.append("description", description);

  const fileInput = document.getElementById("image");
  if (fileInput.files.length > 0) {
    formData.append("image", fileInput.files[0]);
  }

  try {
    const response = await fetch(`${baseurl}/items`, {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "아이템을 저장하지 못했습니다.");
    }
    renderResults([data]);
    document.getElementById("title").value = "";
    document.getElementById("desc").value = "";
    fileInput.value = "";
  } catch (error) {
    showError(error.message);
  }
}

async function searchItems() {
  const query = document.getElementById("query").value.trim();
  if (!query) {
    renderResults([]);
    return;
  }

  try {
    const response = await fetch(
      `${baseurl}/search?query=${encodeURIComponent(query)}`,
    );
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "검색을 완료하지 못했습니다.");
    }
    renderResults(Array.isArray(data.results) ? data.results : []);
  } catch (error) {
    showError(error.message);
  }
}

async function listItems() {
  try {
    const response = await fetch(`${baseurl}/items`);
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "게시글을 불러오지 못했습니다.");
    }
    renderResults(Array.isArray(data) ? data : []);
  } catch (error) {
    showError(error.message);
  }
}

function showError(message) {
  const container = document.getElementById("result");
  container.replaceChildren();
  const error = document.createElement("p");
  error.className = "error";
  error.textContent = `오류: ${message}`;
  container.append(error);
}

function formatDateTime(isoStr) {
  const value = isoStr.endsWith("Z") ? isoStr : `${isoStr}Z`;
  return new Date(value).toLocaleString("ko-KR");
}

function renderResults(items) {
  const container = document.getElementById("result");
  container.replaceChildren();

  if (!items || items.length === 0) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = "검색 결과가 없습니다.";
    container.append(empty);
    return;
  }

  for (const item of items) {
    const card = document.createElement("article");
    card.className = "card";

    const heading = document.createElement("h4");
    heading.textContent = item.title;
    card.append(heading);

    if (item.description) {
      const description = document.createElement("p");
      description.textContent = item.description;
      card.append(description);
    }

    if (item.image_path) {
      const image = document.createElement("img");
      image.src = item.image_path.startsWith("/")
        ? `${baseurl}${item.image_path}`
        : `${baseurl}/${item.image_path}`;
      image.alt = item.title;
      card.append(image);
    }

    if (item.created_at) {
      const timestamp = document.createElement("small");
      timestamp.textContent = formatDateTime(item.created_at);
      card.append(timestamp);
    }

    container.append(card);
  }
}
