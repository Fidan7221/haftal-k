// v1.0.1: Silme/iptal onayı. <form data-onay="Bu ilan silinsin mi?"> gönderilmeden önce sorar.
// Eskiden şablonlarda onsubmit="return confirm(...)" vardı; güvenlik politikası (CSP) satır içi
// JavaScript'i engellediği için onay buraya taşındı. Bu dinleyici, aşağıdakinden ÖNCE çalışır.
document.addEventListener("submit", function (event) {
  var question = event.target.getAttribute("data-onay");
  if (question && !window.confirm(question)) event.preventDefault();
});

// Hafta 14: Uzun süren işlemlerde kullanıcıya geri bildirim.
// <form data-yukleniyor="Ödeme yapılıyor…"> gönderilince düğme devre dışı kalır ve bu yazıyı gösterir.
// Böylece (1) kullanıcı sayfanın donduğunu sanmaz, (2) düğmeye iki kez basılıp aynı istek
// (ör. ödeme) iki kez gönderilmez. Ekran okuyucular aria-busy ile işlemin sürdüğünü duyar.
document.addEventListener("submit", function (event) {
  var form = event.target;
  var text = form.getAttribute("data-yukleniyor");
  if (!text || event.defaultPrevented) return;       // onay penceresinde "İptal" denirse dokunma
  var button = event.submitter || form.querySelector("button[type=submit], button:not([type])");
  if (!button) return;
  setTimeout(function () {                            // önce form gönderilsin, sonra düğme kilitlensin
    button.disabled = true;
    button.setAttribute("aria-busy", "true");
    button.innerHTML = '<span class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>' + text;
  }, 0);
});
