document.addEventListener('DOMContentLoaded', function () {
  var menuBtn = document.getElementById('menuBtn');
  var sidebar = document.getElementById('sidebar');
  if (menuBtn && sidebar) {
    menuBtn.addEventListener('click', function () {
      sidebar.classList.toggle('open');
    });
  }
  setTimeout(function () {
    document.querySelectorAll('.flash-success').forEach(function (el) {
      el.style.display = 'none';
    });
  }, 4000);
});
