---
name: ORIEL
description: Une maison par paysage. Un registre exact, une seule fenêtre.
colors:
  paper: "#F1F1EE"
  paper-2: "#E7E7E2"
  paper-3: "#DADAD3"
  ink: "#17181A"
  ink-raised: "#2C2D30"
  ink-2: "#45464A"
  ink-3: "#64655E"
  rule: "#CCCCC5"
  rule-2: "#A9A9A2"
  copper: "#B7792F"
  copper-ink: "#87531A"
  night: "#141517"
  night-rule: "#2D2E32"
  night-ink: "#ECECE7"
  night-ink-2: "#A6A7A0"
typography:
  display:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "clamp(2.75rem, 1.5rem + 3.6vw, 5rem)"
    fontWeight: 300
    lineHeight: 0.98
    letterSpacing: "-0.032em"
    fontVariation: "'wdth' 110"
  display-house:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "clamp(3.5rem, 1.9rem + 5.6vw, 6rem)"
    fontWeight: 300
    lineHeight: 0.98
    letterSpacing: "-0.036em"
    fontVariation: "'wdth' 116"
  headline:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "clamp(1.875rem, 1.35rem + 1.5vw, 2.75rem)"
    fontWeight: 340
    lineHeight: 1.08
    letterSpacing: "-0.024em"
    fontVariation: "'wdth' 106"
  title:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 440
    lineHeight: 1.22
    letterSpacing: "-0.012em"
    fontVariation: "'wdth' 103"
  register-name:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 400
    lineHeight: 1.2
    letterSpacing: "-0.01em"
    fontVariation: "'wdth' 108"
  lede:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "clamp(1.1875rem, 1.06rem + 0.38vw, 1.375rem)"
    fontWeight: 360
    lineHeight: 1.45
  body:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.6
    fontFeature: "\"lnum\" 1, \"pnum\" 1"
  button:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 540
    letterSpacing: "0.015em"
    fontVariation: "'wdth' 112"
  label:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 560
    lineHeight: 1.35
    letterSpacing: "0.09em"
    fontVariation: "'wdth' 125"
  wordmark:
    fontFamily: "Mona Sans, Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 580
    lineHeight: 1
    letterSpacing: "0.34em"
    fontVariation: "'wdth' 125"
rounded:
  none: "0px"
  dot: "50%"
spacing:
  margin: "clamp(20px, 4.4vw, 64px)"
  gutter: "clamp(20px, 2.6vw, 40px)"
  section: "clamp(96px, 11vw, 168px)"
  section-tight: "clamp(40px, 5vw, 64px)"
  header: "72px"
  hero-pad: "clamp(20px, 2.6vw, 36px)"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: "0 24px"
    height: "48px"
  button-primary-hover:
    backgroundColor: "{colors.ink-raised}"
    textColor: "{colors.paper}"
  button-outline:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: "0 18px"
    height: "40px"
  button-outline-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  button-light:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: "0 24px"
    height: "48px"
  button-disabled:
    backgroundColor: "{colors.paper-3}"
    textColor: "{colors.ink-2}"
  register-row:
    textColor: "{colors.ink}"
    typography: "{typography.register-name}"
    padding: "15px 0 14px"
  annotation-tag:
    backgroundColor: "rgba(241, 241, 238, 0.94)"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "5px 8px 4px"
  sample-mark:
    textColor: "{colors.ink-3}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "2px 5px 1px"
  calendar-day:
    textColor: "{colors.ink}"
    height: "44px"
  calendar-day-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  calendar-day-in-range:
    backgroundColor: "{colors.paper-3}"
  stepper-button:
    rounded: "{rounded.none}"
    width: "44px"
    height: "44px"
---

# Design System: ORIEL

## Overview

**Creative North Star: "Le Registre"**

ORIEL se présente comme un registre tenu avec soin : chaque maison est une ligne exacte (nom, paysage, cap de la baie, heure locale, état du soleil), et une seule fenêtre montre la maison choisie. La précision tient lieu de luxe. Le système ne cherche pas à impressionner par la surface ; il donne des chiffres vérifiables (heures de soleil calculées, météo en direct, coordonnées) et laisse les photographies porter l'émotion.

La densité est celle d'un document technique bien composé : beaucoup de papier, des filets fins au lieu de boîtes, une seule couleur d'accent qui ne sert qu'à la lumière. La typographie est une seule famille à largeur variable, légère et large dans les titres, serrée et lisible dans le texte, étendue et espacée dans les étiquettes. Les mouvements sont rares et mesurés : un rideau qui descend sur la baie, un moment d'ouverture au chargement, des survols presque imperceptibles.

Refusé dès la direction : la vidéo plein écran, la grille de cartes de destinations, le titre serif centré.

**Key Characteristics:**
- Papier gris froid et encre presque noire ; aucun dégradé décoratif.
- Filets de registre (1 px) à la place des cartes et des ombres.
- Le cuivre marque la lumière et rien d'autre.
- Mona Sans à largeur variable, de 103 % (titres courants) à 125 % (étiquettes).
- Photographies réelles encadrées comme une baie, annotées par des étiquettes de papier.
- Angles droits partout, sauf les points (soleil, radios, annotations).

## Colors

Une palette de papier et d'encre, froide et presque achromatique, où une seule teinte chaude, le cuivre, signale la lumière.

### Primary
- **Cuivre de baie** (copper) : le soleil quand il est dans la baie. Point d'état « Soleil dans la baie » dans le registre, arc « dans la baie » du diagramme de course du soleil, point du soleil maintenant, icône des moments de lumière, point du favicon. Jamais sur du texte courant : son contraste sur papier est insuffisant.
- **Cuivre encre** (copper-ink) : la version lisible du cuivre, pour les heures de soleil dans la baie écrites en toutes lettres sur les pages maisons, et pour le curseur de saisie.

### Neutral
- **Papier** (paper) : le fond de toutes les pages claires.
- **Papier ombré** (paper-2) : survol des lignes d'options, ligne choisie, mois en cours.
- **Papier gris** (paper-3) : fond des cadres photo avant chargement, jours compris dans un séjour, bouton désactivé.
- **Encre** (ink) : texte principal, boutons pleins, filet de tête de registre, jour sélectionné.
- **Encre relevée** (ink-raised) : survol du bouton plein, à peine plus claire que l'encre.
- **Encre seconde** (ink-2) : texte secondaire, chapeaux, navigation au repos, marque de haute saison du calendrier.
- **Encre tierce** (ink-3) : métadonnées, étiquettes, mentions « tarif fictif ».
- **Filet** (rule) : séparateurs de lignes du registre et des listes.
- **Filet appuyé** (rule-2) : bordures de contrôles (boutons de quantité, cases de légende), barre de défilement.
- **Nuit** (night), **filet de nuit** (night-rule), **encre de nuit** (night-ink), **encre de nuit seconde** (night-ink-2) : la bande de fin de page et le pied de page, posés sur une photographie de nuit.

### Named Rules
**The Copper Is Light Rule.** Le cuivre ne marque que la lumière du soleil (dans la baie, maintenant, aux heures de lumière). Une saison, un prix, un état de réservation ou un bouton ne prennent jamais le cuivre.

**The Paper And Ink Rule.** Les surfaces sont du papier ou de la nuit, rien entre les deux. Pas de carte colorée, pas de fond teinté pour « mettre en valeur ».

## Typography

**Display Font:** Mona Sans (avec Helvetica Neue, Helvetica, Arial)
**Body Font:** Mona Sans (même famille)
**Label Font:** Mona Sans à largeur 125 %

**Character:** Une seule famille variable, jouée sur deux axes : la graisse descend quand la taille monte (titres à 300, texte à 400), et la largeur s'ouvre pour les grands titres et les étiquettes. Le résultat est calme, large et précis, sans recours à une seconde police.

### Hierarchy
- **Display** (300, clamp 2,75 à 5 rem, interligne 0,98, largeur 110 %) : le titre de chaque page. Sur les pages maisons, le nom de la maison monte jusqu'à 6 rem à 116 %.
- **Headline** (340, clamp 1,875 à 2,75 rem, 1,08, largeur 106 %) : titres de section.
- **Title** (440, 1,375 rem, 1,22) : titres d'articles et de blocs.
- **Register name** (400, 1,25 rem, 1,2, largeur 108 %) : nom des maisons dans le registre ; passe à 580 sur la ligne active.
- **Lede** (360, clamp 1,1875 à 1,375 rem, 1,45, encre seconde, 34 ch) : la phrase sous un titre.
- **Body** (400, 1,0625 rem, 1,6, 68 ch maximum) : texte courant, chiffres alignés proportionnels.
- **Label** (560, 0,6875 rem, capitales, espacement 0,09 em, largeur 125 %) : en-têtes de colonnes, intitulés de données, mentions de démonstration.

### Named Rules
**The Proportional Figures Rule.** Les chiffres sont alignés et proportionnels (`lnum`, `pnum`). Le jeu tabulaire de Mona Sans est monospace avec un zéro barré : il donne un air de terminal que le registre refuse. L'alignement des colonnes vient de la grille, pas de la chasse fixe.

**The Light Display Rule.** Plus un titre est grand, plus il est léger et large. Un titre de page n'est jamais en gras.

## Layout

Une page est une colonne de 1440 px au plus, avec une marge latérale fluide (margin) et une gouttière (gutter). Les sections sont séparées par un grand blanc (section, 96 à 168 px) plutôt que par des fonds ou des traits pleine largeur.

Le premier écran de l'accueil et des pages maisons est une grille à deux colonnes, texte à gauche, baie à droite, dans un rapport 1 / 0,68. La baie occupe la hauteur de l'écran moins l'en-tête (au moins 620 px, au plus 1100 px) ; sa légende prend la place qu'il lui faut et la photo le reste. Les six légendes de l'accueil partagent une même case de grille : la plus haute fixe la hauteur, rien ne saute quand la maison change.

Les données se présentent en lignes de registre : colonnes fixes pour le cap et l'heure, colonnes souples pour les noms, un filet sous chaque ligne et un filet d'encre sous l'en-tête.

Sous 1024 px, la grille du premier écran passe à une colonne, dans l'ordre titre, chapeau, baie (format 4:5), registre, prix, actions. Sous 860 px, la navigation devient un menu déroulant sous l'en-tête. Sous 768 px, la bande de fin de page assombrit davantage sa photo pour que le texte se pose sur la nuit. Sous 720 px, le calendrier de réservation n'affiche qu'un mois, le pied de page passe à une colonne et le filet des annotations raccourcit à 22 px.

## Elevation & Depth

Le système est plat. La profondeur vient de l'ordre de lecture, des filets et des photographies, pas des ombres. Il n'y a aucune ombre portée sur une surface. Les deux seules ombres sont des halos de lisibilité, sur les annotations posées sur les photos.

### Shadow Vocabulary
- **Halo du point d'annotation** (`box-shadow: 0 0 0 0.5px rgba(23, 24, 26, 0.35), 0 1px 3px rgba(0, 0, 0, 0.3)`) : le point clair reste lisible sur la neige comme sur la roche.
- **Halo du filet d'annotation** (`box-shadow: 0 0 2px rgba(0, 0, 0, 0.45)`) : le filet d'un pixel reste visible sur un ciel clair.

### Named Rules
**The Rule Not Shadow Rule.** Pour séparer deux choses, on trace un filet. Une ombre n'apparaît que pour garder un repère lisible sur une photographie.

## Shapes

Angles droits partout : boutons, cadres photo, étiquettes, cases du calendrier, boutons de quantité, plaques d'annotation (0 px). Le seul cercle est le point : soleil, radios de choix de maison, point d'annotation, marque de haute saison. La photo est toujours un rectangle net, recadré sur un point focal déclaré pour chaque image, jamais un masque organique.

## Components

### Buttons
- **Shape:** angles droits (0 px), hauteur 48 px, padding horizontal 24 px.
- **Primary:** encre pleine, texte papier, typographie bouton (540, largeur 112 %).
- **Hover / Focus:** l'encre s'éclaircit à peine (encre relevée) en 160 ms ; à l'appui, le bouton se réduit à 97 %. Le focus clavier est un contour d'encre de 2 px décalé de 3 px.
- **Outline (petit):** 40 px de haut, fond transparent, bord d'encre ; au survol il se remplit d'encre. Sert à « Réserver » dans l'en-tête.
- **Light:** papier sur la bande de nuit.
- **Disabled:** papier gris et encre seconde, sans réaction au survol.
- **Lien flèche:** texte souligné d'un filet et flèche dessinée de 16 px qui avance de 3 px au survol ; c'est l'action secondaire à côté d'un bouton.

### Registre
- **Ligne:** nom de la maison, paysage, cap de la baie, heure locale, état du soleil (icône dessinée et mot), séparées par un filet. La ligne active prend un filet d'encre et un nom en 580, et sa flèche apparaît.
- **Comportement:** survoler une ligne (après 90 ms d'intention) ou y placer le focus fait descendre la maison dans la baie, en rideau de 640 ms (`cubic-bezier(0.77, 0, 0.175, 1)`). Une transition interrompue garde à l'écran la couche réellement visible.

### Baie et annotations (signature)
- **Baie:** cadre vertical pleine hauteur, photo recadrée sur son point focal, légende chiffrée dessous (nom, lieu, coordonnées, prix « dès … la nuit » marqué « tarif fictif », actions).
- **Annotations:** un point clair, un filet d'un pixel de 32 px (22 px sur mobile), puis une petite plaque de papier à 94 % : étiquette en capitales étendues, valeur dessous. Placées en pourcentage de l'image ; une annotation sortie du recadrage ou sans place d'un côté comme de l'autre est masquée, et la plaque change de côté quand il le faut.
- **Ouverture:** au premier chargement, la baie s'ouvre (900 ms), la photo se pose (1400 ms), les annotations apparaissent à partir de 420 ms et leurs filets se tracent depuis le point.

### Inputs / Fields
- **Choix de maison:** lignes de registre avec un radio rond de 16 px, une vignette 56 × 64 et le prix ; la ligne choisie passe sur papier ombré.
- **Options:** case carrée de 18 px à bord d'encre, remplie d'encre avec une coche dessinée quand elle est cochée.
- **Quantités:** boutons carrés de 44 px à bord de filet appuyé, qui se réduisent à 94 % à l'appui.
- **Calendrier:** cases de 44 px ; jour libre au survol cerné d'encre, jours du séjour en papier gris, jours choisis en encre pleine, nuits réservées barrées, aujourd'hui souligné, haute saison marquée d'un point d'encre seconde de 3 px.
- **Focus:** contour d'encre de 2 px sur toute la ligne ou la case.

### Navigation
- **Style:** mot-symbole ORIEL en capitales étendues très espacées (0,34 em) ; liens en 0,875 rem, encre seconde au repos.
- **États:** un filet se trace sous le lien au survol (260 ms) et reste sous la page en cours. L'en-tête est collant et ne prend un filet qu'une fois la page défilée.
- **Mobile:** un bouton « Menu » ouvre une liste pleine largeur en grands titres légers séparés par des filets.

### Mention de démonstration
- **Style:** étiquette en capitales étendues dans un cadre de filet appuyé, encre tierce, posée à côté de chaque prix inventé (« tarif fictif »).

## Do's and Don'ts

### Do:
- **Do** séparer les éléments par des filets d'un pixel (rule) et réserver le filet d'encre aux têtes de liste et à la ligne active.
- **Do** réserver le cuivre (#B7792F) à la lumière du soleil, et utiliser le cuivre encre (#87531A) quand cette lumière s'écrit en texte.
- **Do** écrire les chiffres en alignés proportionnels et aligner les colonnes par la grille.
- **Do** garder les angles droits (0 px) sur tout ce qui n'est pas un point.
- **Do** encadrer les photographies réelles avec un point focal déclaré, et nommer ce qu'elles montrent par une annotation quand c'est une baie.
- **Do** marquer chaque prix inventé d'une mention visible « tarif fictif ».
- **Do** limiter les mouvements aux transitions qui expliquent quelque chose (le rideau de la baie, le tracé du filet), avec une version en fondu court quand le mouvement est réduit.

### Don't:
- **Don't** utiliser le cuivre pour une saison, un prix, un état ou un bouton.
- **Don't** poser une ombre portée sur une surface ; la seule ombre admise est le halo de lisibilité d'une annotation sur photo.
- **Don't** construire une page en grille de cartes de destinations, ni ouvrir sur une vidéo plein écran, ni centrer un titre serif.
- **Don't** placer une petite étiquette au-dessus d'un titre : les dates et métadonnées vont sous le titre et son chapeau.
- **Don't** utiliser le jeu de chiffres tabulaires de Mona Sans (monospace, zéro barré).
- **Don't** arrondir les boutons, les cadres ou les étiquettes.
