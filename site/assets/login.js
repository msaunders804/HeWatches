/* The records page is named after the password's SHA-256, so the password is never in this source. */
(function () {
  var form = document.getElementById("login"), input = document.getElementById("pw"), msg = document.getElementById("msg");
  function deny() {
    msg.textContent = "ACCESS DENIED";
    input.value = "";
    input.focus();
  }
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var word = input.value.toUpperCase().replace(/[^A-Z]/g, "");
    if (!word) return deny();
    msg.style.color = "";
    msg.textContent = "VERIFYING...";
    var url = "r/" + sha256Hex(word).slice(0, 32) + ".html";
    if (location.protocol === "file:") { location.href = url; return; }
    fetch(url, { method: "HEAD", cache: "no-store" }).then(function (r) {
      if (r.ok) location.href = url; else deny();
    }).catch(deny);
  });
})();
