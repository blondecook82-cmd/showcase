const projectForm = document.getElementById("projectForm");
const progressBar = document.getElementById("progress-bar");
const progressWrapper = document.getElementById("progress-wrapper");
const statusText = document.getElementById("progress-status");

projectForm.addEventListener("submit", function (e) {
  e.preventDefault(); // On empêche le rechargement immédiat
  e.stopPropagation()

  const formData = new FormData(projectForm);
  const xhr = new XMLHttpRequest();

  // Afficher la barre
  progressWrapper.classList.remove("d-none");

  // 1. Suivre la progression de l'upload
  xhr.upload.addEventListener("progress", function (e) {
    if (e.lengthComputable) {
      const percent = (e.loaded / e.total) * 100;
      progressBar.style.width = percent.toFixed(0) + "%";
      progressBar.innerText = percent.toFixed(0) + "%";

      if (percent === 100) {
        statusText.innerText = "Traitement par le serveur (patience)...";
      }
    }
  });

  // 2. Gérer la réponse du serveur
  xhr.onreadystatechange = function () {
    if (xhr.readyState === XMLHttpRequest.DONE) {
      if (xhr.status === 200 || xhr.status === 201) {
        // Succès : on redirige vers le dashboard
        window.location.href = "/profile/me/projects/";
      } else {
        // Erreur : on affiche l'alerte
        alert("Erreur lors de l'envoi. Vérifiez les champs du formulaire.");
        progressWrapper.classList.add("d-none");
      }
    }
  };

  // 3. Envoyer la requête
  xhr.open(
    "POST",
    projectForm.getAttribute("action") || window.location.href,
    true,
  );
  // On n'oublie pas le header de sécurité Django !
  xhr.setRequestHeader("X-CSRFToken", "{{ csrf_token }}");
  xhr.send(formData);
});
