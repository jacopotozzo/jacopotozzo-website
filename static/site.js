/* Email address: hover (or tap) to reveal "copy address" and "send an email". */
(function () {
  "use strict";

  document.documentElement.classList.add("js");

  /* Abstract buttons: show the text in a panel under the row of links. */
  document.querySelectorAll(".item__toggle").forEach(function (button) {
    var panel = document.getElementById(button.getAttribute("aria-controls"));
    if (!panel) return;
    button.addEventListener("click", function () {
      var open = panel.classList.toggle("is-open");
      button.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var field = document.createElement("textarea");
      field.value = text;
      field.setAttribute("readonly", "");
      field.style.position = "fixed";
      field.style.opacity = "0";
      document.body.appendChild(field);
      field.select();
      try {
        document.execCommand("copy") ? resolve() : reject();
      } catch (err) {
        reject(err);
      }
      document.body.removeChild(field);
    });
  }

  document.querySelectorAll(".email").forEach(function (box) {
    var trigger = box.querySelector(".email__trigger");
    var button = box.querySelector("[data-copy]");
    var label = button ? button.textContent : "";
    var timer;

    function close() {
      box.classList.remove("is-open");
      trigger.setAttribute("aria-expanded", "false");
    }

    trigger.addEventListener("click", function () {
      var open = box.classList.toggle("is-open");
      trigger.setAttribute("aria-expanded", open ? "true" : "false");
    });

    if (button) {
      button.addEventListener("click", function () {
        copy(button.getAttribute("data-copy")).then(function () {
          button.textContent = "Copied";
        }).catch(function () {
          button.textContent = "Press Ctrl+C";
        }).then(function () {
          clearTimeout(timer);
          timer = setTimeout(function () {
            button.textContent = label;
            close();
          }, 1600);
        });
      });
    }

    box.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        close();
        trigger.focus();
      }
    });
  });

  document.addEventListener("click", function (event) {
    document.querySelectorAll(".email.is-open").forEach(function (box) {
      if (!box.contains(event.target)) {
        box.classList.remove("is-open");
        box.querySelector(".email__trigger").setAttribute("aria-expanded", "false");
      }
    });
  });
})();
