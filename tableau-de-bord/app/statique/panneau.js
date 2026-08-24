/* Ecriture d'un statut ou d'un commentaire, sans recharger la page.
 *
 * Pas de framework : une delegation d'evenements et un fetch. Le meme candidat
 * apparait deux fois dans la page — une ligne de table et une carte, selon la
 * largeur — et les deux portent la meme `data-cle`, donc les deux se mettent a
 * jour ensemble.
 */
(function () {
  "use strict";

  function bloc(element) {
    return element.closest("tr") || element.closest(".candidat-carte");
  }

  function jumeaux(cle) {
    return document.querySelectorAll('[data-cle="' + CSS.escape(cle) + '"]');
  }

  function dire(controles, texte, classe) {
    var etat = controles.querySelector(".etat-ecriture");
    if (!etat) return;
    etat.textContent = texte;
    etat.className = "etat-ecriture " + (classe || "");
  }

  function compteur(valeur, delta) {
    var puce = document.querySelector('.puce[data-statut="' + CSS.escape(valeur) + '"] .nombre');
    if (!puce) return;
    var nombre = parseInt(puce.textContent, 10);
    if (!isNaN(nombre)) puce.textContent = Math.max(nombre + delta, 0);
  }

  function retirerDeLaVue(cle, nouveauStatut, filtre, ancienStatut) {
    compteur(ancienStatut, -1);
    compteur(nouveauStatut, +1);

    // Les filtres sont cumulatifs : la ligne ne sort de la vue que si son
    // nouveau statut n'est dans aucun des filtres actifs.
    var actifs = (filtre || "").split(",").filter(Boolean);
    if (actifs.indexOf(nouveauStatut) !== -1) return;
    jumeaux(cle).forEach(function (controles) {
      var conteneur = bloc(controles);
      if (!conteneur) return;
      conteneur.classList.add("sortant");
      setTimeout(function () { conteneur.remove(); }, 600);
    });
  }

  function confirmer(controles, message, envoyer) {
    var ancienne = controles.querySelector(".confirmation");
    if (ancienne) ancienne.remove();

    var boite = document.createElement("div");
    boite.className = "confirmation";

    var texte = document.createElement("p");
    texte.textContent = message;

    var oui = document.createElement("button");
    oui.type = "button";
    oui.className = "bouton principal";
    oui.textContent = "Confirmer";

    var non = document.createElement("button");
    non.type = "button";
    non.className = "bouton";
    non.textContent = "Annuler";

    var actions = document.createElement("span");
    actions.className = "actions";
    actions.appendChild(oui);
    actions.appendChild(non);

    boite.appendChild(texte);
    boite.appendChild(actions);
    controles.appendChild(boite);

    oui.addEventListener("click", function () { boite.remove(); envoyer(true); });
    non.addEventListener("click", function () {
      boite.remove();
      var choix = controles.querySelector(".statut");
      if (choix) choix.value = controles.dataset.statutActuel || choix.value;
      dire(controles, "", "");
    });
    oui.focus();
  }

  function envoyerVers(controles, charge) {
    function tenter(confirme) {
      var corps = Object.assign({ cle: controles.dataset.cle }, charge);
      if (confirme) corps.confirme = true;

      dire(controles, "…", "");

      fetch("/d/" + encodeURIComponent(controles.dataset.domaine) + "/candidat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(corps)
      }).then(function (reponse) {
        return reponse.json().then(function (donnees) {
          return { code: reponse.status, donnees: donnees };
        });
      }).then(function (issue) {
        if (issue.code === 409 && !confirme && issue.donnees.erreur &&
            charge.statut === "retenue") {
          confirmer(controles, issue.donnees.erreur, tenter);
          return;
        }
        if (issue.code !== 200) {
          dire(controles, issue.donnees.erreur || "Échec", "mauvais");
          return;
        }

        dire(controles, "enregistré", "bon");
        var ancienStatut = controles.dataset.statutActuel;
        jumeaux(issue.donnees.cle).forEach(function (autre) {
          autre.dataset.statutActuel = issue.donnees.statut;
          var choix = autre.querySelector(".statut");
          if (choix) choix.value = issue.donnees.statut;
          var mot = autre.querySelector(".commentaire-champ");
          if (mot && mot !== document.activeElement) mot.value = issue.donnees.commentaire;
        });

        if (charge.statut && charge.statut !== ancienStatut) {
          retirerDeLaVue(issue.donnees.cle, issue.donnees.statut,
                         controles.dataset.filtre, ancienStatut);
        }
      }).catch(function () {
        dire(controles, "Serveur injoignable", "mauvais");
      });
    }

    tenter(false);
  }

  /* --- Actions du domaine : chercher, re-proposer, reprendre, reveiller --- */

  function direAction(texte, classe) {
    var zone = document.querySelector(".etat-action");
    if (!zone) return;
    zone.textContent = texte;
    zone.className = "etat-action " + (classe || "");
  }

  function lancerAction(bouton) {
    var barre = bouton.closest(".actions");
    if (!barre) return;

    direAction("…", "");
    bouton.disabled = true;

    fetch("/d/" + encodeURIComponent(barre.dataset.domaine) + "/action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: bouton.dataset.action })
    }).then(function (reponse) {
      return reponse.json().then(function (donnees) {
        return { code: reponse.status, donnees: donnees };
      });
    }).then(function (issue) {
      bouton.disabled = false;
      if (issue.code !== 200) {
        direAction(issue.donnees.erreur || "Échec", "mauvais");
        return;
      }
      direAction(issue.donnees.message, "bon");
      if (bouton.dataset.action === "reveiller") {
        // Le catalogue et le temoin viennent de changer : la page ment deja.
        setTimeout(function () { location.reload(); }, 900);
      }
    }).catch(function () {
      bouton.disabled = false;
      direAction("Serveur injoignable", "mauvais");
    });
  }

  document.addEventListener("click", function (evenement) {
    var bouton = evenement.target.closest("[data-action]");
    if (!bouton) return;

    var avertissement = bouton.dataset.avertissement;
    if (!avertissement) { lancerAction(bouton); return; }

    var barre = bouton.closest(".actions");
    var ancrage = barre.closest(".barre-domaine") || barre;
    if (ancrage.parentNode.querySelector(".confirmation")) return;

    var boite = document.createElement("div");
    boite.className = "confirmation";
    var texte = document.createElement("p");
    texte.textContent = avertissement;
    var oui = document.createElement("button");
    oui.type = "button";
    oui.className = "bouton principal";
    oui.textContent = "Continuer";
    var non = document.createElement("button");
    non.type = "button";
    non.className = "bouton";
    non.textContent = "Annuler";
    var choix = document.createElement("span");
    choix.className = "actions";
    choix.appendChild(oui);
    choix.appendChild(non);
    boite.appendChild(texte);
    boite.appendChild(choix);
    ancrage.parentNode.insertBefore(boite, ancrage.nextSibling);

    oui.addEventListener("click", function () { boite.remove(); lancerAction(bouton); });
    non.addEventListener("click", function () { boite.remove(); });
    oui.focus();
  });

  /* --- Statut et commentaire --- */

  document.addEventListener("change", function (evenement) {
    var choix = evenement.target.closest(".statut");
    if (!choix) return;
    var controles = choix.closest(".controles");
    if (!controles) return;
    envoyerVers(controles, { statut: choix.value });
  });

  document.addEventListener("change", function (evenement) {
    var mot = evenement.target.closest(".commentaire-champ");
    if (!mot) return;
    var controles = mot.closest(".controles");
    if (!controles) return;
    if (mot.value === (controles.dataset.commentaireActuel || "")) return;
    controles.dataset.commentaireActuel = mot.value;
    envoyerVers(controles, { commentaire: mot.value });
  });
})();
