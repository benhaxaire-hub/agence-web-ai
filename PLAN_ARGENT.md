# Plan pour encaisser les premiers euros (≈ 1 h, coût 0 €)

L'idée : vendre des sites internet à des artisans locaux qui n'en ont pas, **en leur montrant leur site déjà fait**.
L'outil fait le travail lourd (trouver les entreprises, fabriquer les maquettes, les contrôler) ; vous faites ce qui exige un humain : appeler, valider, signer, encaisser.

## Déjà fait pendant la nuit (dans votre base Turso `agence`)
- **826 entreprises réelles** autour du Havre (SIRENE officiel, 10 métiers, rayon 30 km), chacune avec sa source.
- **64 maquettes de sites** prêtes et contrôlées, pour des PME locales : récentes ou avec salariés, sans grand groupe ni franchise.
- Contrôle web sur 6 d'entre elles : **aucun site internet trouvé**. Ce sont donc les bonnes cibles.
- Rien n'a été envoyé, publié ni payé.

Ce que l'outil ne peut pas faire seul, et ne doit pas faire : contacter quelqu'un en votre nom, signer, facturer. Pour encaisser légalement, il faut aussi un statut (voir l'étape 0).

## Étapes du matin
0. **Statut (si vous n'en avez pas)** : micro-entreprise, inscription **gratuite** sur formalites.entreprise.gouv.fr (≈ 20 min). Le SIRET arrive sous quelques jours ; vous pouvez prospecter en attendant, mais vous ne facturerez qu'avec lui.
1. **Mettre l'appli en ligne** : `DEPLOY_NETLIFY.md` (gratuit, ≈ 5 min). Sans cela, les liens de démo ne s'ouvrent pas chez le client.
   Jeton Turso : en créer un sans expiration (celui de la nuit expire sous 48 h et n'a été conservé nulle part).
2. **Paramètres → Votre entreprise** : nom, téléphone, e-mail. Ils apparaissent dans les e-mails et les devis.
3. **Accueil → « À appeler »** (ou Plus → À appeler) : tout se fait sur cette page, sur le téléphone.
   - *Voir la démo* (30 s) puis *Valider la démo* si elle est correcte.
   - *PagesJaunes* / *Google Maps* ouvrent la recherche du numéro (SIRENE ne publie pas les téléphones) ; le noter avec sa source → *Enregistrer*.
   - *Appeler* (script dépliable en haut de page), puis *SMS avec la démo* : message prérempli avec le lien.
   - Noter le résultat : *Appelé*, *Intéressé*, *Rappeler*, *Pas intéressé* ou *Ne plus contacter*.
4. **E-mail** (si le prospect le préfère) : fiche prospect → *Préparer un e-mail* ; puis Commercial → *Autoriser l'envoi* → *Ouvrir dans ma messagerie*.
5. **Devis** : depuis la fiche prospect, formule « Site vitrine » (399 €) ou « One-page » (249 €), avec maintenance à 39 €/mois.

## Script d'appel (60 secondes)
> Bonjour, [prénom] de [votre entreprise], au Havre. Je fais des sites internet pour les artisans du coin.
> Je n'ai pas trouvé de site pour [entreprise], alors je vous en ai préparé un exemple, gratuit et sans engagement. Il n'est pas publié.
> Je peux vous l'envoyer par SMS pour que vous jetiez un œil ? … Parfait. Si ça vous plaît, on le complète avec vos photos et vos vraies prestations, à partir de 249 €.

Si la personne dit non ou « ne m'appelez plus », cochez *ne plus contacter* sur la fiche (`opt_out`).

## Ordre de grandeur (hypothèse, pas une promesse)
2 signatures sur 24 appels (64 démos disponibles) × 399 € = **≈ 800 €**, plus 2 × 39 €/mois de maintenance.
La file des agents continue ensuite toute seule (fonction planifiée toutes les 15 min) : elle trouve et note de nouveaux prospects chaque jour.
