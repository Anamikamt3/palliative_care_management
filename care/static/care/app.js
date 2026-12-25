const search = document.getElementById("search");
search?.addEventListener("input", () => {
  const q = search.value.toLowerCase();
  document.querySelectorAll(".patient").forEach(row => {
    row.style.display = row.textContent.toLowerCase().includes(q) ? "" : "none";
  });
});
