// Get the parts of the page we need to control
const pages = document.querySelectorAll(".page");
const navLinks = document.querySelectorAll(".navbar a");
const projects = document.querySelectorAll(".project");
const projectCount = document.getElementById("project-count");
let currentProject = 0;

// ---------- 1. SHOW ONE PAGE AT A TIME ----------
function showPage(id) {
  // show the page with this id, hide all the others
  for (const page of pages) {
    if (page.id === id) {
      page.classList.add("active");
    } else {
      page.classList.remove("active");
    }
  }

  // the cover page moves the navbar to the bottom (see style.css)
  if (id === "home") {
    document.body.classList.add("cover");
  } else {
    document.body.classList.remove("cover");
  }

  // the "hello" page counts as Home, so Home stays highlighted
  let highlighted = id;
  if (id === "hello") {
    highlighted = "home";
  }

  // make the matching nav link bold
  for (const link of navLinks) {
    if (link.dataset.page === highlighted) {
      link.classList.add("active");
    } else {
      link.classList.remove("active");
    }
  }
}

// Every nav link (and the pointer on the cover) has data-page="..."
// When clicked, we show that page.
const clickableItems = document.querySelectorAll("[data-page]");
for (const item of clickableItems) {
  item.addEventListener("click", function (event) {
    event.preventDefault();
    showPage(item.dataset.page);
  });
}

// ---------- 2. SHOW ONE PROJECT AT A TIME ----------
function showProject(number) {
  // go back to the first project after the last, and the reverse
  if (number >= projects.length) {
    number = 0;
  }
  if (number < 0) {
    number = projects.length - 1;
  }
  currentProject = number;

  // show the chosen project, hide the others
  for (let i = 0; i < projects.length; i++) {
    if (i === currentProject) {
      projects[i].classList.add("active");
    } else {
      projects[i].classList.remove("active");
    }
  }

  // update the "1 / 3" counter
  projectCount.textContent = (currentProject + 1) + " / " + projects.length;
}

document.getElementById("next-project").addEventListener("click", function () {
  showProject(currentProject + 1);
});

document.getElementById("prev-project").addEventListener("click", function () {
  showProject(currentProject - 1);
});

// ---------- 3. START ON THE COVER PAGE ----------
showPage("home");