# Hope Buds Club 🌱

Site officiel du **Hope Buds Club**, club scientifique de la Faculté des
Sciences de l'Université d'Alger 1 : écologie, biodiversité, économie
circulaire et sensibilisation.

👉 **Site officiel : https://hopebudsclub.github.io/**

Suivez le club : [Instagram](https://www.instagram.com/hopebudsclub/) ·
[TikTok](https://www.tiktok.com/@hopebudsclub) ·
[Facebook](https://www.facebook.com/HopeBudsClub)

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `index.html` | La page (HTML et CSS, sans framework), bilingue français / anglais. Un sommaire en haut du fichier explique son organisation. |
| `app.js` | Tout le JavaScript du site, un bloc commenté par fonctionnalité (textes français, quiz, formulaire d'inscription…). |
| `theme.js` | Petit script lancé avant l'affichage : thème clair/sombre, langue, et refus d'être affiché dans le cadre d'un autre site. |
| `fonts/` | Les polices du site (Cormorant, Hanken Grotesk, JetBrains Mono, licence SIL OFL), hébergées ici : la page ne contacte aucun service tiers. |
| `apps-script/` | Le Google Apps Script qui reçoit les inscriptions, les enregistre dans le Google Sheet du club et envoie l'e-mail de confirmation, avec son guide d'installation (`GUIDE.md`). |
| `evenements/` | Une page par grand événement annuel (`evenements/<nom>/index.html`), avec leur style (`evenements.css`) et leur script (`evenement.js` : langue, thème, visionneuse de photos). |
| `manifest.webmanifest`, `sw.js` | Ce qui rend le site **installable comme une app** (écran d'accueil du téléphone, ordinateur) : le manifeste donne le nom, les icônes et les couleurs ; `sw.js` garde une copie des pages et des fichiers pour lire le site sans connexion (les pages sont toujours prises en ligne d'abord). Le bouton « Installer l'app » du pied de page n'apparaît que si le navigateur le permet (sur iPhone : explications pour Safari). |
| `img/` | Le logo, les icônes de l'app (`img/app/`) et les photos des événements (`img/evenements/<nom>/`, deux tailles par photo, sans métadonnées). |
| `tools/build-events.py` | Génère les pages d'événements et les cartes de l'accueil : tous les textes (FR/EN) et légendes sont dedans. Après une modification : `python tools/build-events.py`. |
| `tools/serve-local.py` | Serveur pour tester le site sur votre ordinateur (voir « Modifier le site »). Jamais utilisé en ligne. |
| `.nojekyll` | Indique à GitHub Pages de publier les fichiers tels quels. |

## Modifier le site

1. Modifiez `index.html` ou `app.js`, puis vérifiez avec le serveur local
   du dépôt : `python tools/serve-local.py`, puis http://localhost:8765.
   Il adapte la politique de sécurité à votre ordinateur, et seulement là :
   le site en ligne n'autorise aucune adresse locale.
2. Ne mettez **jamais** de `<script>…</script>` ni d'attribut `onclick="…"`
   dans `index.html` : la politique de sécurité de la page les bloque.
   Tout le code va dans `app.js`. Cette politique (ligne `Content-Security-Policy`
   en haut de `index.html`) n'autorise que les fichiers de ce site et le script
   d'inscription du club : si l'adresse du site ou du script change, ou si vous
   ajoutez un service externe, mettez-la à jour. Ouvrir `index.html` par un
   double-clic ne marche pas : utilisez le serveur local ci-dessus.
3. Après avoir modifié `app.js` ou `theme.js`, changez le numéro `?v=…` de
   sa balise `<script>` dans `index.html`, pour que les visiteurs reçoivent
   la nouvelle version.
4. En local, le formulaire utilise la clé de test de Cloudflare : le vrai
   script refuse ces preuves, donc un envoi depuis votre ordinateur échoue
   (« vérification anti-robot ») et n'enregistre rien. Pour un vrai test,
   inscrivez-vous sur le site en ligne : cela crée une vraie ligne et envoie
   un vrai e-mail.
5. Faites un commit et un push sur `main` : GitHub Pages met le site à jour
   en une à deux minutes.

Vous voulez proposer une amélioration ? Ouvrez une pull request : elle sera
relue par le bureau avant toute mise en ligne.

## Droits et sécurité

- © 2026 Hope Buds Club, **tous droits réservés** : voir [LICENSE](LICENSE).
  La reproduction ou la republication du site est interdite sans autorisation.
- Pour signaler un problème de sécurité, voir [SECURITY.md](SECURITY.md).
