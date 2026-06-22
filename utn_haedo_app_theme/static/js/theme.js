(function () {
  document.documentElement.dataset.utnTheme = "haedo";

  var yearNodes = document.querySelectorAll("[data-current-year]");
  for (var index = 0; index < yearNodes.length; index += 1) {
    yearNodes[index].textContent = String(new Date().getFullYear());
  }
}());
