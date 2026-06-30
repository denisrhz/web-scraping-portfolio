// Scraped Data Dashboard — loads the pipeline's JSON output and renders it.
const fmt = (n) => n.toLocaleString("en-US");
const gbp = (n) => "£" + n.toFixed(2);

let DATA = [];
let view = [];
let sortKey = "price";
let sortDir = -1;

async function init() {
  try {
    DATA = await (await fetch("books.json")).json();
  } catch (e) {
    document.getElementById("stats").innerHTML =
      '<div class="stat"><div class="v">—</div><div class="k">Could not load books.json</div></div>';
    return;
  }
  view = [...DATA];
  renderStats();
  renderPriceBands();
  renderRatings();
  sortAndRender();
  wireUp();
}

function renderStats() {
  const n = DATA.length;
  const avg = DATA.reduce((s, d) => s + d.price, 0) / n;
  const inStock = DATA.filter((d) => d.in_stock).length;
  const avgRating = DATA.reduce((s, d) => s + d.rating, 0) / n;
  const stats = [
    { v: fmt(n), k: "Products scraped" },
    { v: gbp(avg), k: "Average price" },
    { v: avgRating.toFixed(2) + " ★", k: "Average rating" },
    { v: Math.round((inStock / n) * 100) + "%", k: "In stock" },
  ];
  document.getElementById("stats").innerHTML = stats
    .map((s) => `<div class="stat"><div class="v">${s.v}</div><div class="k">${s.k}</div></div>`)
    .join("");
  document.getElementById("hero-count").textContent = fmt(n);
}

function barChart(elId, entries) {
  const max = Math.max(...entries.map((e) => e.count), 1);
  document.getElementById(elId).innerHTML = entries
    .map(
      (e) => `
      <div class="bar-row">
        <span class="bar-label">${e.label}</span>
        <span class="bar-track"><span class="bar-fill" data-w="${(e.count / max) * 100}"></span></span>
        <span class="bar-val">${fmt(e.count)}</span>
      </div>`
    )
    .join("");
  // animate widths after paint
  requestAnimationFrame(() =>
    document.querySelectorAll(`#${elId} .bar-fill`).forEach((el) => (el.style.width = el.dataset.w + "%"))
  );
}

function renderPriceBands() {
  const order = ["<£20", "£20-40", "£40-60", "£60+"];
  const counts = Object.fromEntries(order.map((b) => [b, 0]));
  DATA.forEach((d) => (counts[d.price_band] = (counts[d.price_band] || 0) + 1));
  barChart("price-bands", order.map((b) => ({ label: b, count: counts[b] })));
}

function renderRatings() {
  const entries = [5, 4, 3, 2, 1].map((r) => ({
    label: "★".repeat(r),
    count: DATA.filter((d) => d.rating === r).length,
  }));
  barChart("ratings", entries);
}

function sortAndRender() {
  view.sort((a, b) => {
    const x = a[sortKey], y = b[sortKey];
    if (typeof x === "string") return x.localeCompare(y) * sortDir;
    return (x - y) * sortDir;
  });
  const rows = view
    .map(
      (d) => `
      <tr>
        <td>${escapeHtml(d.title)}</td>
        <td class="num">${gbp(d.price)}</td>
        <td class="num"><span class="stars">${"★".repeat(d.rating)}</span></td>
        <td><span class="pill ${d.in_stock ? "in" : "out"}">${d.in_stock ? "In stock" : "Out"}</span></td>
      </tr>`
    )
    .join("");
  document.getElementById("rows").innerHTML = rows;
  document.getElementById("shown").textContent = fmt(view.length);
  document.getElementById("total").textContent = fmt(DATA.length);
}

function wireUp() {
  document.getElementById("search").addEventListener("input", (e) => {
    const q = e.target.value.toLowerCase().trim();
    view = q ? DATA.filter((d) => d.title.toLowerCase().includes(q)) : [...DATA];
    sortAndRender();
  });
  document.querySelectorAll("th[data-sort]").forEach((th) =>
    th.addEventListener("click", () => {
      const key = th.dataset.sort;
      sortDir = sortKey === key ? -sortDir : -1;
      sortKey = key;
      sortAndRender();
    })
  );
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

init();
