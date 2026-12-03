// Brain-teaser widget used on the home page and the dashboard. Every puzzle is expert level.
(function () {
  const root = document.getElementById("puzzle");
  if (!root) return;
  const PUZZLES = [
    { seq: [2, 12, 36, 80, 150], opts: [216, 242, 252, 288], ans: 252, why: "Each term is n³ + n²: 1+1, 8+4, 27+9, 64+16, 125+25. The next is 216 + 36 = 252." },
    { seq: [3, 7, 16, 35, 74], opts: [148, 153, 155, 160], ans: 153, why: "Double the term and add 1, 2, 3, 4, 5 in turn. So 74 × 2 + 5 = 153." },
    { seq: [1, 4, 10, 20, 35], opts: [50, 54, 56, 60], ans: 56, why: "The gaps are 3, 6, 10, 15 (triangular numbers), so the next gap is 21 and the answer is 35 + 21 = 56." },
    { seq: [1, 3, 6, 11, 18, 29], opts: [40, 42, 44, 47], ans: 42, why: "The gaps are the prime numbers 2, 3, 5, 7, 11. The next prime is 13, so 29 + 13 = 42." },
    { seq: [5, 11, 23, 47, 95], opts: [143, 181, 190, 191], ans: 191, why: "Double and add 1 each time: 95 × 2 + 1 = 191." },
    { seq: [2, 10, 30, 68, 130], opts: [200, 212, 222, 240], ans: 222, why: "Each term is n³ + n: 2, 10, 30, 68, 130. For n = 6 that is 216 + 6 = 222." },
    { seq: [4, 6, 12, 30, 90], opts: [180, 270, 315, 360], ans: 315, why: "Multiply by 1.5, 2, 2.5, 3. The next multiplier is 3.5, so 90 × 3.5 = 315." },
    { seq: [4, 9, 25, 49, 121], opts: [144, 169, 196, 225], ans: 169, why: "These are the squares of the primes 2, 3, 5, 7, 11. The next prime is 13, and 13² = 169." },
    { seq: [0, 1, 1, 2, 4, 7, 13, 24], opts: [37, 42, 44, 48], ans: 44, why: "Each term is the sum of the three before it: 7 + 13 + 24 = 44." },
    { seq: [6, 11, 21, 41, 81], opts: [121, 151, 161, 162], ans: 161, why: "Double and subtract 1 each time: 81 × 2 − 1 = 161." },
  ];
  const puzzle = PUZZLES[Math.floor(Math.random() * PUZZLES.length)];
  const seq = root.querySelector(".puzzle-seq"), options = root.querySelector(".puzzle-options"), note = root.querySelector(".puzzle-note");
  puzzle.seq.forEach(function (n) { const d = document.createElement("div"); d.className = "tile"; d.textContent = n; seq.appendChild(d); });
  const blank = document.createElement("div"); blank.className = "tile tile-blank"; blank.textContent = "?"; seq.appendChild(blank);
  puzzle.opts.forEach(function (n) { const b = document.createElement("button"); b.type = "button"; b.dataset.v = n; b.textContent = n; options.appendChild(b); });
  options.addEventListener("click", function (e) {
    const btn = e.target.closest("button");
    if (!btn || blank.classList.contains("solved")) return;
    if (Number(btn.dataset.v) === puzzle.ans) {
      btn.classList.add("right"); blank.textContent = puzzle.ans; blank.classList.add("solved");
      note.textContent = "Yes! " + puzzle.why;
    } else {
      btn.classList.remove("wrong"); void btn.offsetWidth; btn.classList.add("wrong");
      note.textContent = "Not quite. Look for a pattern in the gaps or in how each number is built.";
    }
  });
})();
