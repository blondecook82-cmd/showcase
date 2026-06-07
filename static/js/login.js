const togglePassword = document.querySelector("#togglePassword");
const password = document.querySelector("#id_password");
const eyeIcon = document.querySelector("#eyeIcon");

togglePassword.addEventListener("click", function (e) {
  // Switcher le type
  const type =
    password.getAttribute("type") === "password" ? "text" : "password";
  password.setAttribute("type", type);

  // Changer l'icône dynamiquement
  if (type === "text") {
    eyeIcon.setAttribute("data-lucide", "eye-off");
  } else {
    eyeIcon.setAttribute("data-lucide", "eye");
  }

  // Rafraîchir Lucide pour changer l'icône
  lucide.createIcons();
});

lucide.createIcons();
