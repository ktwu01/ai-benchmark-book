window.MathJax = {
  tex: {
    inlineMath: [["\\(", "\\)"]],
    displayMath: [["\\[", "\\]"]],
    processEscapes: true,
    processEnvironments: true
  },
  options: {
    ignoreHtmlClass: ".*|",
    processHtmlClass: "arithmatex"
  }
};

function syncLanguageSwitcherLinks() {
  const links = Array.from(document.querySelectorAll(".md-select__link[hreflang]"));
  if (links.length < 2) return;

  // Store each language's resolved root pathname on first sight for the current page load
  let defaultRoot = null;
  const roots = new Map();
  for (const link of links) {
    const baseHref = link.getAttribute("data-lang-root") || link.getAttribute("href");
    if (!link.hasAttribute("data-lang-root")) {
      link.setAttribute("data-lang-root", baseHref);
    }
    const resolved = new URL(baseHref, window.location.href).pathname.replace(/\/?$/, "/");
    roots.set(link, resolved);
    if (defaultRoot === null || resolved.length < defaultRoot.length) {
      defaultRoot = resolved;
    }
  }
  if (!defaultRoot || !window.location.pathname.startsWith(defaultRoot)) return;

  // Strip site root and any active non-default locale prefix to extract current chapter slug
  let slug = window.location.pathname.slice(defaultRoot.length);
  for (const rootPath of roots.values()) {
    if (rootPath !== defaultRoot) {
      const prefix = rootPath.slice(defaultRoot.length);
      if (prefix && slug.startsWith(prefix)) {
        slug = slug.slice(prefix.length);
        break;
      }
    }
  }

  for (const link of links) {
    const targetRoot = roots.get(link);
    if (targetRoot) {
      link.setAttribute("href", targetRoot + slug + window.location.hash);
    }
  }
}

function initPageEnhancements() {
  syncLanguageSwitcherLinks();
  if (window.MathJax && window.MathJax.startup && window.MathJax.typesetPromise) {
    window.MathJax.startup.output.clearCache();
    window.MathJax.typesetClear();
    window.MathJax.texReset();
    window.MathJax.typesetPromise();
  }
}

if (typeof document$ !== "undefined") {
  document$.subscribe(() => {
    initPageEnhancements();
  });
} else {
  document.addEventListener("DOMContentLoaded", initPageEnhancements);
}
