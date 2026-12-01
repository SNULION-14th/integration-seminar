// XSS 재현 문자열
// <img src=x onerror="alert('echo hi~')">
// <img src=x onerror="window.addEventListener('keydown',e=>console.log(e.key))">

const baseurl = "http://localhost:8000";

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

  // 기존의 dummy code를 삭제하고 아래로 대체
  fetch(`${baseurl}/items`, {
    method: "POST",
    body: formData,
  })
    .then((response) => response.json())
    .then((data) => {
      renderResults([data]);
    })
    .catch((err) => {
      showError(err);
    });
}

function searchItems() {
  const query = document.getElementById("query").value;
  fetch(`${baseurl}/search?query=${encodeURIComponent(query)}`)
    .then((response) => response.json())
    .then((data) => {
      if (Array.isArray(data.results)) {
        renderResults(data.results);
      } else {
        renderResults([]);
      }
    })
    .catch((err) => {
      showError(err);
    });
}

function listItems() {
  fetch(`${baseurl}/items`)
    .then((response) => response.json())
    .then((items) => renderResults(items))
    .catch((err) => showError(err));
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

function renderResults(items) {
  const container = document.getElementById("result");
  container.replaceChildren();
  if (!items || items.length === 0) {
    const message = document.createElement("p");
    message.textContent = "결과가 없습니다.";
    container.append(message);
    return;
  }
  for (const item of items) {
    const card = document.createElement("div");
    card.className = "card";

    const title = document.createElement("h4");
    title.textContent = item.title ?? "";
    const description = document.createElement("p");
    description.textContent = item.description ?? "";
    card.append(title, description);

    // 서버가 생성하는 업로드 파일명만 허용해 임의 URL을 로드하지 않는다.
    if (
      typeof item.image_path === "string" &&
      /^uploads\/[a-f0-9]{32}\.(?:png|jpe?g|gif|webp|bmp|avif)$/i.test(
        item.image_path,
      )
    ) {
      const image = document.createElement("img");
      image.src = `${baseurl}/${item.image_path}`;
      image.alt = "아이템 이미지";
      image.style.maxWidth = "100px";
      card.append(image);
    }

    const date = document.createElement("small");
    date.style.color = "#666";
    date.textContent = item.created_at ? formatDateTime(item.created_at) : "";
    card.append(date);
    container.append(card);
  }
}

function showError(error) {
  const message = document.createElement("p");
  message.style.color = "red";
  message.textContent = `Error: ${error}`;
  document.getElementById("result").replaceChildren(message);
}
