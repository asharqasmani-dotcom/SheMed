(() => {
  const path = window.location.pathname.replace(/\/+$/, "") || "/";
  const header = document.querySelector(".site-header");
  const dropdowns = [...document.querySelectorAll(".site-nav__dropdown")];

  document.querySelectorAll(".site-nav__link").forEach((link) => {
    const href = link.getAttribute("href");
    if (!href) return;
    const normalized = href.replace(/\/+$/, "") || "/";
    if (normalized === path || (normalized !== "/" && path.startsWith(normalized))) {
      link.classList.add("is-active");
    }
  });

  dropdowns.forEach((dropdown) => {
    const toggle = dropdown.querySelector(".site-nav__dropdown-toggle");
    const links = [...dropdown.querySelectorAll(".site-nav__dropdown-link")];
    const open = () => {
      dropdown.classList.add("is-open");
      toggle?.setAttribute("aria-expanded", "true");
    };
    const close = () => {
      dropdown.classList.remove("is-open");
      toggle?.setAttribute("aria-expanded", "false");
    };

    links.forEach((link) => {
      const href = (link.getAttribute("href") || "").replace(/\/+$/, "") || "/";
      if (href === path || (href !== "/" && path.startsWith(href))) {
        dropdown.classList.add("is-active");
        link.classList.add("is-active");
      }
    });

    toggle?.addEventListener("click", (event) => {
      event.stopPropagation();
      const isOpen = dropdown.classList.contains("is-open");
      dropdowns.forEach((item) => {
        item.classList.remove("is-open");
        item.querySelector(".site-nav__dropdown-toggle")?.setAttribute("aria-expanded", "false");
      });
      if (!isOpen) open();
    });

    dropdown.addEventListener("mouseenter", open);
    dropdown.addEventListener("mouseleave", close);
  });

  const seenHeadings = new Set();
  document.querySelectorAll("h2").forEach((heading) => {
    const text = heading.textContent.replace(/\s+/g, " ").trim().toLowerCase();
    if (!text) return;
    const section = heading.closest("section");
    if (!section) return;
    if (seenHeadings.has(text)) {
      section.classList.add("refresh-hidden-duplicate");
      return;
    }
    seenHeadings.add(text);
  });

  const articlePages = path.startsWith("/blog/") || path.startsWith("/app-article/");
  if (articlePages) {
    const headings = [...document.querySelectorAll("main h2")].slice(0, 6);
    if (headings.length > 2) {
      const nav = document.createElement("nav");
      nav.className = "refresh-article-nav";
      nav.setAttribute("aria-label", "On this page");
      headings.forEach((heading, index) => {
        if (!heading.id) heading.id = `section-${index + 1}`;
        const anchor = document.createElement("a");
        anchor.href = `#${heading.id}`;
        anchor.textContent = heading.textContent.trim();
        nav.appendChild(anchor);
      });
      const main = document.querySelector("main");
      if (main) main.before(nav);
    }
  }

  document.querySelectorAll('a[href*="my.shemed.co.uk/weight-loss/setup"]').forEach((link) => {
    if (!link.dataset.enhancedLabel && link.textContent.trim().length < 24) {
      link.dataset.enhancedLabel = "true";
      if (/get started/i.test(link.textContent) || /get offer/i.test(link.textContent)) return;
      link.textContent = "Start your journey";
    }
  });

  if (header) {
    const syncHeaderState = () => {
      header.classList.toggle("site-header--scrolled", window.scrollY > 24);
    };

    syncHeaderState();
    window.addEventListener("scroll", syncHeaderState, { passive: true });
  }

  document.addEventListener("click", (event) => {
    dropdowns.forEach((dropdown) => {
      if (!dropdown.contains(event.target)) {
        dropdown.classList.remove("is-open");
        dropdown.querySelector(".site-nav__dropdown-toggle")?.setAttribute("aria-expanded", "false");
      }
    });
  });
})();
