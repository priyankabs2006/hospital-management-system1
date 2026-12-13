document.addEventListener('DOMContentLoaded', function () {
  var menuBtn = document.getElementById('menuBtn');
  var sidebar = document.getElementById('sidebar');
  if (menuBtn && sidebar) {
    menuBtn.addEventListener('click', function () {
      sidebar.classList.toggle('open');
    });
  }
  document.querySelectorAll('.chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      document.getElementById('username').value = chip.dataset.u;
      document.getElementById('password').value = chip.dataset.p;
    });
  });
  setTimeout(function () {
    document.querySelectorAll('.flash-success').forEach(function (el) {
      el.style.display = 'none';
    });
  }, 4000);
});
