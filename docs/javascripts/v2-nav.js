// Versions 2 and 3 (decisions V2-TEAL, 2026-12-16, and V3-BORDEAUX, 2026-12-22): a section of the menu
// whose pages all belong to one of these versions (front matter "status: v2" or "status: v3") gets the
// class md-nav__item--v2 or md-nav__item--v3, shown in teal or bordeaux by extra.css. A section that also
// holds pages of another version keeps its colour. Links of the table of contents are ignored.
document.querySelectorAll(".md-nav--primary .md-nav__item--nested").forEach((item) => {
  const links = [...item.querySelectorAll("a.md-nav__link")].filter((link) => !link.closest(".md-nav--secondary"));
  ["v2", "v3"].forEach((version) => {
    if (links.length > 0 && links.every((link) => link.querySelector(`.md-status--${version}`))) {
      item.classList.add(`md-nav__item--${version}`);
    }
  });
});
