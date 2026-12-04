// Interroge l'API PHP toutes les 10 secondes et redessine le classement.
async function afficher() {
  const etat = document.getElementById("etat");
  try {
    const reponse = await fetch("api/classement.php");
    const data = await reponse.json();
    document.getElementById("titre").textContent = data.titre;
    document.querySelector("#classement tbody").innerHTML = data.classement.map((e, i) =>
      `<tr><td>${i + 1}</td><td>${e.nom}</td><td>${e.j}</td><td>${e.v}</td><td>${e.pm}</td><td>${e.pe}</td><td>${e.pts}</td><td>${e.diff}</td></tr>`).join("");
    document.getElementById("leader").textContent =
      data.classement.length ? "Leader : " + data.classement[0].nom : "Aucun match";
    etat.textContent = data.matchs + " matchs · mis à jour à " + new Date().toLocaleTimeString("fr-FR");
  } catch (erreur) {
    etat.textContent = "Serveur injoignable : lancez le serveur PHP.";
  }
}
afficher();
setInterval(afficher, 10000);