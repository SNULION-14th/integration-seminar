// <img src=x onerror="alert(`echo hi~`)">
// <img src=x onerror="document.addEventListener(`keydown`,e=>console.log(e.key))">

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

  fetch(`${baseurl}/items/`, {
    method: "POST",
    body: formData,
  })
    .then(parseJsonOrThrow)
    .then((data) => {
      renderResults([data]);
    })
    .catch(renderError);
}

function searchItems() {
  const query = document.getElementById("query").value;
  fetch(`${baseurl}/search/?query=${encodeURIComponent(query)}`)
    .then(parseJsonOrThrow)
    .then((data) => {
      renderResults(Array.isArray(data.results) ? data.results : []);
    })
    .catch(renderError);
}

function loadAllItems() {
  fetch(`${baseurl}/items/`)
    .then(parseJsonOrThrow)
    .then((data) => {
      renderResults(Array.isArray(data.results) ? data.results : []);
    })
    .catch(renderError);
}

function parseJsonOrThrow(response) {
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  return response.json();
}

function renderError(err) {
  const container = document.getElementById("result");
  const p = document.createElement("p");
  p.style.color = "red";
  p.textContent = `Error: ${err}`;
  container.replaceChildren(p);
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

const SAFE_IMAGE_PATH = /^uploads\/[A-Za-z0-9_-]+(\.[A-Za-z0-9]+)?$/;

function createCard(item) {
  const card = document.createElement("div");
  card.className = "card";

  const title = document.createElement("h4");
  title.textContent = item.title ?? "";
  card.appendChild(title);

  const desc = document.createElement("p");
  desc.textContent = item.description || "";
  card.appendChild(desc);

  if (typeof item.image_path === "string" && SAFE_IMAGE_PATH.test(item.image_path)) {
    const img = document.createElement("img");
    img.src = `${baseurl}/${item.image_path}`;
    img.alt = "";
    img.style.maxWidth = "100px";
    card.appendChild(img);
  }
  card.appendChild(document.createElement("br"));

  const time = document.createElement("small");
  time.style.color = "#666";
  time.textContent = item.created_at ? formatDateTime(item.created_at) : "";
  card.appendChild(time);

  return card;
}

function renderResults(items) {
  const container = document.getElementById("result");
  if (!items || items.length === 0) {
    const p = document.createElement("p");
    p.textContent = "결과가 없습니다.";
    container.replaceChildren(p);
    return;
  }
  container.replaceChildren(...items.map(createCard));
}
