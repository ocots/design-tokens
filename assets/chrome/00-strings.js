// The bar at the top of the site, as on the documentations of control-toolbox.org
// (DocumenterVitepress). Quarto writes the title, the search field, the tools (GitHub) and
// the light/dark switch; this script arranges them and adds
//   - on the left, a button that folds the menu on the left (key "ocots-sidebar"), then one that
//     opens the table of contents of the course in a window, when the site has that page;
//   - on the right, in this order: the versions of the site, when it is published in
//     versions; the languages of the page; one button that expands or collapses every
//     foldable block; the palette, which opens the window "Appearance" (model, size and width of
//     the text, pinning of the bar at the top, width of the menu, form of the boxes, links), with a
//     line that explains the choice under the mouse or the focus; on a chapter, the open book,
//     which opens the window "Reading" (what the page shows); then the light/dark switch, and
//     GitHub last.
// The name of a button of the bar shows in a tooltip (tippy, loaded by Quarto), under the mouse
// and at the keyboard focus.
// Its texts follow the language of the page (<html lang>): OCOTS_STRINGS, French or English.
//
// The brand (the title of the site, and its logo when it has one) goes to the top of the
// menu on the left, as on control-toolbox.org; a site without a logo gets a monogram, the
// initials of its title (ocotsMonogram). The bar keeps the brand on a phone, and when the
// menu is folded (ocots-site.scss).
//
// Previous and next, at the bottom of the page: Quarto writes the text of the menu, short
// ("TP 1"); when the page holds the full titles of the pages (a JSON object, page -> title,
// in script#ocots-page-titles, written by the engine of the courses), they replace it
// ("TP 1 · Suites réelles en Julia").
//
// The settings are on <html> (data-ocots-*), set before the first paint by
// color-scheme.html; the CSS (ocots-site.scss) reads them.
//
// The languages: the filter of a multilingual site writes, in the page, a paragraph
// p.ocots-lang with a link to the same page in each other language; this script moves it
// into a menu of the bar.
//
// Versions: the site of a version is in its folder of gh-pages (v0.1.0/, stable/, dev/...),
// and the root holds versions.js, as Documenter writes it: `var DOC_VERSIONS = [...]`, the
// names of the folders, newest first. Without it (a local build), there is no menu.
var OCOTS_STRINGS = {
  fr: {
    sidebar: "Replier ou déplier le menu", contents: "Table des matières", search: "Rechercher",
    language: "Langue de la page", expand: "Tout déplier", collapse: "Tout replier",
    appearance: "Apparence", close: "Fermer", kept: "Gardé sur cet appareil",
    reset: "Réinitialiser", versions: "Versions de ce document",
    madeWith: "Fait avec", and: "et", licensed: "Contenu sous licence",
    size: "Taille du texte", sizeSmall: "Petite", sizeNormal: "Normale", sizeLarge: "Grande",
    sizeWhy: "Agrandit ou réduit le texte de la page, sans toucher aux menus.",
    sizeSmallHint: "Plus de texte à l'écran.", sizeNormalHint: "La taille du site.",
    sizeLargeHint: "Pour lire de loin ou se reposer les yeux.",
    width: "Largeur du texte", widthNormal: "Normale", widthWide: "Large", widthFull: "Pleine",
    widthWhy: "La longueur des lignes du texte, entre les menus.",
    widthNormalHint: "Une ligne de longueur de lecture.",
    widthWideHint: "Un texte plus large, les menus aux bords.",
    widthFullHint: "Le texte prend toute la place entre les menus.",
    navbar: "Barre du haut", navbarAuto: "Automatique", navbarPinned: "Épinglée",
    navbarWhy: "Ce que fait la barre des boutons pendant la lecture.",
    navbarAutoHint: "Se masque pendant la descente et revient à la remontée.",
    navbarPinnedHint: "Reste visible pendant la lecture.",
    model: "Modèle", modelPoly: "Poly", modelDocs: "Docs", modelSobre: "Sobre",
    modelWhy: "L'allure générale : la police, l'interligne et les encadrés.",
    modelPolyHint: "L'aspect d'un document imprimé, avec des encadrés à filet.",
    modelDocsHint: "L'aspect d'une documentation : Barlow, des encadrés teintés.",
    modelSobreHint: "Sans cadre, pour lire longtemps.",
    font: "Police", fontModel: "Modèle", fontSerif: "Computer Modern", fontBase: "Barlow",
    fontLegible: "Atkinson", fontWhy: "La police du texte.",
    fontModelHint: "La police du modèle choisi plus haut.",
    fontSerifHint: "La police à empattements du PDF.", fontBaseHint: "La police du menu et des titres.",
    fontLegibleHint: "Atkinson Hyperlegible, dessinée pour la basse vision.",
    menu: "Largeur du menu", menuNarrow: "Étroit", menuNormal: "Normal", menuWide: "Large",
    menuWhy: "La place du menu de gauche, celui des pages.",
    menuNarrowHint: "Un menu étroit, plus de place pour le texte.",
    menuNormalHint: "La largeur du site (plus étroite sur tablette).",
    menuWideHint: "Un menu large, pour les titres longs.",
    boxes: "Encadrés", boxesDefault: "Modèle", boxesBracket: "Filet", boxesShaded: "Teinte",
    boxesPlain: "Sans", boxesWhy: "La forme des définitions, des énoncés et des remarques.",
    boxesDefaultHint: "La forme du modèle choisi plus haut.",
    boxesBracketHint: "Un filet à gauche et dessous.", boxesShadedHint: "Un fond teinté.",
    boxesPlainHint: "Ni filet ni teinte.",
    colours: "Couleurs des encadrés", coloursDefault: "Par défaut",
    coloursDefaultHint: "Les couleurs du document, celles de son PDF.",
    coloursWhy: "Les couleurs des définitions, des énoncés et des exercices.",
    links: "Liens", linksColour: "Couleur", linksUnderlined: "Soulignés",
    linksWhy: "Ce qui distingue un lien dans le texte.",
    linksColourHint: "La couleur seule ; soulignés si le système demande plus de contraste.",
    linksUnderlinedHint: "Un trait sous chaque lien, en plus de la couleur.",
    reading: "Lecture", all: "Tout afficher",
    mode: "Mode de lecture", modeAll: "Complet", modeFocus: "Concentré", modeResults: "Résultats",
    modeCustom: "Personnalisé",
    modeWhy: "Ce que la page montre. Les numéros ne changent pas, et rien n'est perdu.",
    modeAllHint: "Tout le cours, avec ses compléments.",
    modeFocusHint: "Le cours seul : sans activités, Lean, Explorer ni coulisses.",
    modeResultsHint: "Les titres, les définitions et les énoncés, sans le texte autour.",
    modeCustomHint: "Vous partez du mode en cours, et vous cochez ce que vous voulez voir.",
    proofs: "Preuves", proofsFolded: "Repliées", proofsOpen: "Dépliées", proofsHidden: "Masquées",
    proofsWhy: "Un réglage à part : il se combine avec tous les modes, sans toucher aux solutions.",
    proofsFoldedHint: "Un titre à ouvrir sous chaque énoncé.",
    proofsOpenHint: "Toutes ouvertes à l'arrivée sur la page.", proofsHiddenHint: "Même leur titre disparaît.",
    content: "Ce que la page montre", always: "Titres, définitions et énoncés (toujours)",
    kinds: {
      text: ["Texte courant", "Les paragraphes entre les blocs."],
      examples: ["Exemples", "Les exemples du cours."], remarks: ["Remarques", "Les remarques du cours."],
      figures: ["Figures", "Les figures, fixes ou interactives."],
      quiz: ["Quiz", "Les questions posées dans la page."],
      activities: ["Activités", "Les ateliers et ce qui les présente."],
      exercises: ["Exercices", "Les exercices et leurs solutions."],
      lean: ["Lean et Explorer", "Les preuves en Lean et les fenêtres Explorer."],
      "making-of": ["Coulisses", "Comment les figures ont été faites."]
    },
    notes: { focus: "Mode concentré", results: "Résultats seuls", custom: "Mode personnalisé",
             proofs: "Preuves masquées" },
    names: { fr: "Français", en: "English" }
  },
  en: {
    sidebar: "Fold or unfold the menu", contents: "Table of contents", search: "Search",
    language: "Language of the page", expand: "Expand all", collapse: "Collapse all",
    appearance: "Appearance", close: "Close", kept: "Kept on this device",
    reset: "Reset", versions: "Versions of this document",
    madeWith: "Made with", and: "and", licensed: "Content licensed under",
    size: "Size of the text", sizeSmall: "Small", sizeNormal: "Normal", sizeLarge: "Large",
    sizeWhy: "Makes the text of the page larger or smaller, not the menus.",
    sizeSmallHint: "More text on the screen.", sizeNormalHint: "The size of the site.",
    sizeLargeHint: "To read from afar or to rest your eyes.",
    width: "Width of the text", widthNormal: "Normal", widthWide: "Wide", widthFull: "Full",
    widthWhy: "The length of the lines of the text, between the menus.",
    widthNormalHint: "A line of reading length.",
    widthWideHint: "A wider text, the menus at the edges.",
    widthFullHint: "The text takes all the room between the menus.",
    navbar: "Top bar", navbarAuto: "Automatic", navbarPinned: "Pinned",
    navbarWhy: "What the bar of buttons does while you read.",
    navbarAutoHint: "Hides on the way down and returns on the way up.",
    navbarPinnedHint: "Stays visible while reading.",
    model: "Model", modelPoly: "Notes", modelDocs: "Docs", modelSobre: "Sober",
    modelWhy: "The general look, with its font, its line spacing and its boxes.",
    modelPolyHint: "The look of a printed document, with ruled boxes.",
    modelDocsHint: "The look of a documentation, Barlow and tinted boxes.",
    modelSobreHint: "No frames, for long reading.",
    font: "Font", fontModel: "Model", fontSerif: "Computer Modern", fontBase: "Barlow",
    fontLegible: "Atkinson", fontWhy: "The font of the text.",
    fontModelHint: "The font of the model chosen above.",
    fontSerifHint: "The serif font of the PDF.", fontBaseHint: "The font of the menu and the titles.",
    fontLegibleHint: "Atkinson Hyperlegible, drawn for low vision.",
    menu: "Width of the menu", menuNarrow: "Narrow", menuNormal: "Normal", menuWide: "Wide",
    menuWhy: "The room of the menu on the left, the one of the pages.",
    menuNarrowHint: "A narrow menu, more room for the text.",
    menuNormalHint: "The width of the site (narrower on a tablet).",
    menuWideHint: "A wide menu, for long titles.",
    boxes: "Boxes", boxesDefault: "Model", boxesBracket: "Bracket", boxesShaded: "Shaded",
    boxesPlain: "Plain", boxesWhy: "The form of the definitions, statements and remarks.",
    boxesDefaultHint: "The form of the model chosen above.",
    boxesBracketHint: "A rule on the left and below.", boxesShadedHint: "A tinted background.",
    boxesPlainHint: "No rule, no tint.",
    colours: "Box colours", coloursDefault: "Default",
    coloursDefaultHint: "The colours of the document, those of its PDF.",
    coloursWhy: "The colours of the definitions, statements and exercises.",
    links: "Links", linksColour: "Colour", linksUnderlined: "Underlined",
    linksWhy: "What tells a link from the text.",
    linksColourHint: "The colour only; underlined if the system asks for more contrast.",
    linksUnderlinedHint: "A line under each link, with the colour.",
    reading: "Reading", all: "Show all",
    mode: "Reading mode", modeAll: "Complete", modeFocus: "Focused", modeResults: "Results",
    modeCustom: "Custom",
    modeWhy: "What the page shows. The numbers do not change, and nothing is lost.",
    modeAllHint: "The whole course, with its extras.",
    modeFocusHint: "The course alone, without activities, Lean, Explorer or making-of.",
    modeResultsHint: "The titles, definitions and statements, without the text around them.",
    modeCustomHint: "You start from the current mode and tick what you want to see.",
    proofs: "Proofs", proofsFolded: "Folded", proofsOpen: "Open", proofsHidden: "Hidden",
    proofsWhy: "A setting apart, which goes with every mode and leaves the solutions alone.",
    proofsFoldedHint: "A title to open under each statement.",
    proofsOpenHint: "All open when you arrive on the page.", proofsHiddenHint: "Even their title disappears.",
    content: "What the page shows", always: "Titles, definitions and statements (always)",
    kinds: {
      text: ["Running text", "The paragraphs between the blocks."],
      examples: ["Examples", "The examples of the course."], remarks: ["Remarks", "The remarks of the course."],
      figures: ["Figures", "The figures, still or interactive."],
      quiz: ["Quizzes", "The questions asked in the page."],
      activities: ["Activities", "The workshops and what introduces them."],
      exercises: ["Exercises", "The exercises and their solutions."],
      lean: ["Lean and Explorer", "The proofs in Lean and the windows Explorer."],
      "making-of": ["Making-of", "How the figures were made."]
    },
    notes: { focus: "Focused mode", results: "Results only", custom: "Custom mode",
             proofs: "Proofs hidden" },
    names: { fr: "Français", en: "English" }
  }
};
