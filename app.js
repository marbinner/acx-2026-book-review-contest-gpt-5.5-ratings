const DATA = window.ACX_REVIEW_DATA;

const state = {
  query: "",
  sort: "rank",
  tag: "all",
  band: "all",
  minScore: 1,
};

const els = {
  statsStrip: document.querySelector("#statsStrip"),
  searchInput: document.querySelector("#searchInput"),
  sortSelect: document.querySelector("#sortSelect"),
  tagSelect: document.querySelector("#tagSelect"),
  minScore: document.querySelector("#minScore"),
  minScoreLabel: document.querySelector("#minScoreLabel"),
  resetButton: document.querySelector("#resetButton"),
  bandTabs: document.querySelectorAll("[data-band]"),
  histogram: document.querySelector("#histogram"),
  topList: document.querySelector("#topList"),
  resultCount: document.querySelector("#resultCount"),
  reviewList: document.querySelector("#reviewList"),
};

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatNumber(value) {
  return Number(value).toLocaleString("en-US");
}

function scoreBand(score) {
  if (score >= 8) return "finalist";
  if (score >= 7) return "strong";
  if (score >= 5) return "middle";
  return "low";
}

function bandLabel(band) {
  return {
    finalist: "Finalist tier",
    strong: "Strong",
    middle: "Middle",
    low: "Low",
  }[band] || "All";
}

function reviewText(review) {
  return [
    review.title,
    review.slug,
    review.confidence,
    review.prediction,
    review.tags.join(" "),
    review.strengths.join(" "),
    review.weaknesses.join(" "),
  ].join(" ").toLowerCase();
}

function filteredReviews() {
  const query = state.query.trim().toLowerCase();
  const reviews = DATA.reviews.filter((review) => {
    if (review.score < state.minScore) return false;
    if (state.tag !== "all" && !review.tags.includes(state.tag)) return false;
    if (state.band !== "all" && scoreBand(review.score) !== state.band) return false;
    if (query && !reviewText(review).includes(query)) return false;
    return true;
  });

  reviews.sort((a, b) => {
    if (state.sort === "score") return b.score - a.score || a.rank - b.rank;
    if (state.sort === "title") return a.title.localeCompare(b.title);
    if (state.sort === "words") return b.wordCount - a.wordCount || a.rank - b.rank;
    return a.rank - b.rank;
  });

  return reviews;
}

function renderStats() {
  const stats = DATA.stats;
  const items = [
    ["Reviews", formatNumber(stats.totalReviews)],
    ["Mean score", stats.averageScore.toFixed(2)],
    ["Median", stats.medianScore.toFixed(1)],
    ["Finalist tier", formatNumber(stats.finalistTierCount)],
    ["Range", `${stats.lowestScore.toFixed(1)} - ${stats.topScore.toFixed(1)}`],
  ];

  els.statsStrip.innerHTML = items
    .map(
      ([label, value]) => `
        <div class="stat-item">
          <span>${escapeHtml(label)}</span>
          <strong>${escapeHtml(value)}</strong>
        </div>
      `
    )
    .join("");
}

function renderTagOptions() {
  const options = DATA.tagCounts
    .map(([tag, count]) => `<option value="${escapeHtml(tag)}">${escapeHtml(tag)} (${count})</option>`)
    .join("");
  els.tagSelect.innerHTML = `<option value="all">All tags</option>${options}`;
}

function renderHistogram() {
  const maxCount = Math.max(...DATA.histogram.map((item) => item.count));
  els.histogram.innerHTML = DATA.histogram
    .filter((item) => item.count > 0)
    .map((item) => {
      const height = Math.max(12, Math.round((item.count / maxCount) * 132));
      return `
        <div class="histogram-bar" style="height: ${height}px">
          <span>${item.count}</span>
          <strong>${item.bucket}</strong>
        </div>
      `;
    })
    .join("");
}

function renderTopList() {
  els.topList.innerHTML = DATA.reviews
    .slice(0, 10)
    .map(
      (review) => `
        <li>
          <a href="#${escapeHtml(review.slug)}">${escapeHtml(review.title)}</a>
          <span>${review.score.toFixed(1)}</span>
        </li>
      `
    )
    .join("");
}

function renderReview(review) {
  const band = scoreBand(review.score);
  const strengths = review.strengths.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const weaknesses = review.weaknesses.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const tags = review.tags.map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join("");
  const scoreWidth = Math.round((review.score / 10) * 100);

  return `
    <article class="review-card ${band}" id="${escapeHtml(review.slug)}">
      <div class="review-rank">#${review.rank}</div>
      <div class="review-main">
        <div class="review-heading">
          <div>
            <a class="review-title" href="${escapeHtml(review.url)}">${escapeHtml(review.title)}</a>
            <div class="review-meta">
              <span>${escapeHtml(bandLabel(band))}</span>
              <span>${escapeHtml(review.confidence)} confidence</span>
              <span>${formatNumber(review.wordCount)} words</span>
            </div>
          </div>
          <div class="score-box" aria-label="Score ${review.score.toFixed(1)} out of 10">
            <strong>${review.score.toFixed(1)}</strong>
            <span>out of 10</span>
            <div class="score-meter"><i style="width: ${scoreWidth}%"></i></div>
          </div>
        </div>
        <div class="tag-row">${tags}</div>
        <p class="prediction">${escapeHtml(review.prediction)}</p>
        <div class="evidence-grid">
          <section>
            <h3>Strengths</h3>
            <ul>${strengths}</ul>
          </section>
          <section>
            <h3>Weaknesses</h3>
            <ul>${weaknesses}</ul>
          </section>
        </div>
      </div>
    </article>
  `;
}

function renderReviews() {
  const reviews = filteredReviews();
  els.resultCount.textContent = `${formatNumber(reviews.length)} of ${formatNumber(DATA.reviews.length)} reviews`;
  els.reviewList.innerHTML = reviews.length
    ? reviews.map(renderReview).join("")
    : `<div class="empty-state">No reviews match the current filters.</div>`;
}

function updateBandButtons() {
  els.bandTabs.forEach((button) => {
    button.classList.toggle("active", button.dataset.band === state.band);
  });
}

function render() {
  els.minScoreLabel.textContent = Number(state.minScore).toFixed(1);
  updateBandButtons();
  renderReviews();
}

function bindEvents() {
  els.searchInput.addEventListener("input", (event) => {
    state.query = event.target.value;
    render();
  });

  els.sortSelect.addEventListener("change", (event) => {
    state.sort = event.target.value;
    render();
  });

  els.tagSelect.addEventListener("change", (event) => {
    state.tag = event.target.value;
    render();
  });

  els.minScore.addEventListener("input", (event) => {
    state.minScore = Number(event.target.value);
    render();
  });

  els.bandTabs.forEach((button) => {
    button.addEventListener("click", () => {
      state.band = button.dataset.band;
      render();
    });
  });

  els.resetButton.addEventListener("click", () => {
    state.query = "";
    state.sort = "rank";
    state.tag = "all";
    state.band = "all";
    state.minScore = 1;
    els.searchInput.value = "";
    els.sortSelect.value = "rank";
    els.tagSelect.value = "all";
    els.minScore.value = "1";
    render();
  });
}

renderStats();
renderTagOptions();
renderHistogram();
renderTopList();
bindEvents();
render();
