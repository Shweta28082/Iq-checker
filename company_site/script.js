const header = document.querySelector("[data-header]");
const navToggle = document.querySelector(".nav-toggle");
const navLinks = document.querySelectorAll(".site-nav a");
const brandLogo = document.querySelector(".brand-logo");
const visitCounterEndpoint = "https://api.counterapi.dev/v1/goodlance-solutions/website-views/up";

function updateHeader() {
  const useLightHeader = window.scrollY > 24 || header.classList.contains("is-open");
  header.classList.toggle("is-scrolled", useLightHeader);

  if (brandLogo) {
    brandLogo.src = useLightHeader ? brandLogo.dataset.logoDark : brandLogo.dataset.logoLight;
  }
}

navToggle.addEventListener("click", () => {
  const expanded = navToggle.getAttribute("aria-expanded") === "true";
  navToggle.setAttribute("aria-expanded", String(!expanded));
  header.classList.toggle("is-open", !expanded);
  updateHeader();
});

navLinks.forEach((link) => {
  link.addEventListener("click", () => {
    navToggle.setAttribute("aria-expanded", "false");
    header.classList.remove("is-open");
    updateHeader();
  });
});

const revealObserver = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        revealObserver.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.16 }
);

document.querySelectorAll(".reveal").forEach((item) => revealObserver.observe(item));
window.addEventListener("scroll", updateHeader, { passive: true });
updateHeader();

async function updateVisitCounter() {
  if (!window.fetch) {
    return;
  }

  try {
    const response = await fetch(visitCounterEndpoint, { cache: "no-store" });

    if (!response.ok) {
      throw new Error("Counter request failed");
    }

    const result = await response.json();
    const rawCount = result.count ?? result.data ?? result.value;
    const count = Number(rawCount);
    const formattedCount = Number.isFinite(count)
      ? new Intl.NumberFormat("en").format(count)
      : String(rawCount || "unavailable");

    console.info(`Goodlance website views: ${formattedCount}`);
  } catch (error) {
    console.info("Goodlance website views: unavailable");
  }
}

updateVisitCounter();
