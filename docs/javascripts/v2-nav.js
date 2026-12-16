// Version 2 (decision V2-TEAL, 2026-12-16): a section of the menu whose pages are all version 2
// pages (front matter "status: v2") gets the class md-nav__item--v2, shown in teal by extra.css.
// A section that also holds older pages keeps its colour. Links of the table of contents are ignored.
document.querySelectorAll(".md-nav--primary .md-nav__item--nested").forEach((item) => {
  const links = [...item.querySelectorAll("a.md-nav__link")].filter((link) => !link.closest(".md-nav--secondary"));
  if (links.length > 0 && links.every((link) => link.querySelector(".md-status--v2"))) {
    item.classList.add("md-nav__item--v2");
  }
});
