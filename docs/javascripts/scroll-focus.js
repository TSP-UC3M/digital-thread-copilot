// Accessibility (STANDARDS.md, Q4): a table or a block of code wider than the screen scrolls sideways. It can
// then receive the focus, so that it also scrolls with the arrow keys of the keyboard.
const markScrollable = () => {
  document.querySelectorAll(".md-typeset__scrollwrap, .md-typeset pre > code").forEach((area) => {
    if (area.scrollWidth > area.clientWidth) {
      area.tabIndex = 0;
    } else {
      area.removeAttribute("tabindex");
    }
  });
};
markScrollable();
["load", "resize"].forEach((moment) => window.addEventListener(moment, markScrollable));
