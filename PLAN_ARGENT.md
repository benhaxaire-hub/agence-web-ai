# Plan pour encaisser les premiers euros (coût 0 €)

Le principe : vendre des sites internet à des artisans locaux qui n'en ont pas, **en leur montrant leur site déjà fait**.
L'outil fait le travail lourd : trouver les entreprises, fabriquer les maquettes, les contrôler, préparer pitchs, e-mails et devis.
Vous faites ce qui exige un humain : valider, appeler, envoyer, signer, encaisser.

## Où on en est (2026-12-21)
- Production : `https://agence-web-ai.netlify.app` (Netlify gratuit, branche `main`), base Turso.
- **826 entreprises réelles** autour du Havre (SIRENE, avec leur source) et **64 maquettes** contrôlées (64/64 `qa_passed`, 0 erreur navigateur, mobile et ordinateur).
- Les noms sont affichés lisiblement (ex. « SAS ENTREPRISE RITZ » → « Entreprise Ritz ») ; le nom légal reste dans les mentions légales.
- Pour chacune des 64 :
  - une **fiche d'appel** (page *À appeler*) avec un pitch personnalisé (nom, métier, ville, ancienneté), la formule conseillée et le lien de démo ;
  - un **e-mail de présentation** en brouillon (page *Commercial*).
- **Devis en un clic** depuis la fiche d'appel. Il porte la formule conseillée, la maintenance, le SIREN et la mention « TVA non applicable, art. 293 B du CGI ». Il reste marqué « BROUILLON » tant que le SIRET et l'adresse manquent.
- Rien n'a été envoyé, publié ni facturé.

## Bloquant n° 1 — à faire par vous (2 min)
La production renvoie **401 à tout visiteur non connecté à Netlify** : la protection d'accès du site est active. Le code de l'application n'y est pour rien.
Conséquences :
- les prospects ne peuvent pas ouvrir leur démo ;
- la fonction planifiée ne peut pas lancer la file ;
- le manifeste ne se charge pas.

À faire : Netlify → *Site configuration* → *Access & security* → *Visitor access* → protection **désactivée** pour la production.
Le mot de passe de l'application continue de protéger l'administration ; seules `/demo/…` et `/api/contact/…` sont publiques.

## Étapes
1. **Paramètres → Votre entreprise** : déjà saisis (nom légal, statut, SIREN, franchise de TVA).
   Restent à compléter :
   - **adresse** (obligatoire sur un devis) ;
   - **téléphone** et **e-mail** (affichés dans le pitch, les SMS et les e-mails) ;
   - **SIRET** dès réception de l'avis de situation INSEE.
2. **À appeler** (sur le téléphone), pour chaque carte :
   1. *Voir la démo* (30 s), puis *Valider la démo*.
   2. Chercher le numéro avec les boutons *PagesJaunes* / *Google Maps* (SIRENE ne publie pas les téléphones), puis *Enregistrer* avec sa source.
   3. *Appeler* en lisant le pitch de la carte, puis *SMS avec la démo*.
   4. Noter le résultat : *Appelé*, *Intéressé*, *Rappeler*, *Pas intéressé* ou *Ne plus contacter*.
3. **Intéressé** → *Préparer le devis* (formule conseillée : vitrine 399 € si l'entreprise a des salariés, one-page 249 € sinon, + maintenance 39 €/mois). Ajustez la formule sur la fiche prospect si besoin (pro 499 €, avancé 649 €).
4. **E-mail** si le prospect le préfère : *Commercial* → brouillon déjà prêt → *Autoriser l'envoi* → *Ouvrir dans ma messagerie* → saisir son adresse (ou l'enregistrer d'abord sur la fiche prospect).
5. **Facturation** : vos statuts démarrent le **01/01/2027**. Prospectez et faites signer dès maintenant, mais émettez devis définitifs et factures à partir de cette date, avec le SIRET.

## Ordre de grandeur (hypothèse, pas une promesse)
Taux de signature de 5 % sur les 64 appels, avec une formule moyenne à 320 € : **≈ 1 000 €**, plus environ 3 × 39 €/mois de maintenance.
La file des agents continue ensuite toute seule toutes les 15 min (une fois la protection Netlify levée) et trouve de nouveaux prospects chaque jour.
