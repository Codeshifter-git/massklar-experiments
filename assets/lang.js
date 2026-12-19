/* maßklar language toggle: En | De.
   German is the source language of every page. English is applied
   client-side: exact dictionary for nav/common/tool text first, then
   phrase and word fallback for the rest. Long article prose is only
   partly covered - a real /en/ version needs generated pages.
   Choice persists in localStorage; ?lang=en / ?lang=de also works. */
(function () {
  "use strict";
  var KEY = "massklar-lang";
  var DICT = {
    "Rechner": "Calculators", "Alle Rechner": "All calculators",
    "Beliebte Rechner": "Popular calculators", "Mehr Rechner": "More calculators",
    "Kategorien": "Categories", "Fragen": "Questions", "Häufige Fragen": "Common questions",
    "Ratgeber": "Guides", "Alle Ratgeber": "All guides", "Alle Ratgeber ansehen": "See all guides",
    "Kontakt": "Contact", "Was ist maßklar?": "What is maßklar?",
    "Über maßklar": "About maßklar", "Startseite": "Home", "Start": "Home",
    "Impressum": "Imprint", "Datenschutz": "Privacy", "Nutzungsbedingungen": "Terms of use",
    "Cookie-Einstellungen": "Cookie settings", "Alle akzeptieren": "Accept all",
    "Ablehnen": "Decline", "Mehr in der Datenschutzerklärung": "More in the privacy policy",
    "Geld & Finanzen": "Money & finance", "Zeit & Datum": "Time & date",
    "Alltag & Wohnen": "Everyday & home", "Rechner nach Kategorien": "Calculators by category",
    "Finde schneller, was du suchst.": "Find what you need, faster.",
    "Alle Rechner auf einen Blick.": "All calculators at a glance.",
    "Alle Rechner ansehen": "See all calculators",
    "Such dir einen Rechner aus und tipp ihn an – und rechne los.": "Pick a calculator, tap it, and start calculating.",
    "Kostenlose Rechner, ohne Anmeldung": "Free calculators, no sign-up",
    "Alle Rechner.": "All calculators.", "Ganz einfach.": "Made simple.",
    "Rechner entdecken": "Explore calculators",
    "Vier Zentimeter auf der Karte, ein Kilometer in echt. So einfach rechnet maßklar.": "Four centimetres on the map, one kilometre for real. That is how simple maßklar is.",
    "Kostenlose Rechner, einfach erklärt.": "Free calculators, explained simply.",
    "maßklar · Einfach rechnen. Klar verstehen.": "maßklar · Calculate simply. Understand clearly.",
    "Ein Hastle-Produkt": "A Hastle product",
    "Maßstabsrechner": "Scale calculator", "Maßstab-Rechner": "Scale calculator",
    "Altersrechner": "Age calculator", "Prozentrechner": "Percentage calculator",
    "BMI-Rechner": "BMI calculator", "Tage-Rechner": "Days calculator",
    "Stunden-Rechner": "Hours calculator", "Arbeitszeitrechner": "Working hours calculator",
    "Indexmiete-Rechner": "Index rent calculator", "Brutto-Netto-Rechner": "Gross-net calculator",
    "Quadratmeter-Rechner": "Square metre calculator", "Schlafzyklus-Rechner": "Sleep cycle calculator",
    "Grundsicherungsgeld-Rechner": "Basic income support calculator",
    "Grundsteuer-Rechner": "Property tax calculator", "Kreditrechner": "Loan calculator",
    "Steuerklassenrechner": "Tax class calculator", "Stundenlohn-Rechner": "Hourly wage calculator",
    "Minijob-Rechner": "Mini-job calculator", "Modellbau-Maßstab": "Model building scale",
    "Modellbau-Maßstabsrechner": "Model building scale calculator",
    "Maßstab": "Scale", "Maßstäbe": "Scales", "Andere Maßstäbe.": "Other scales.",
    "Nahe Maßstäbe": "Nearby scales", "Was ist ein Maßstab?": "What is a scale?",
    "Maßstab berechnen": "Calculate a scale", "Maßstabsformel und Beispiele": "Scale formula and examples",
    "Maßstabsformel mit Beispielen": "Scale formula with examples",
    "Modellgröße berechnen": "Calculate model size", "Hundealter berechnen": "Calculate dog age",
    "Grundsteuer berechnen": "Calculate property tax",
    "In echt": "For real", "Auf der Karte": "On the map", "Auf dem Plan": "On the plan",
    "Auf der Zeichnung": "On the drawing", "Echte Länge": "Real length",
    "Länge in echt": "Length for real", "Länge auf dem Plan": "Length on the plan",
    "Fläche in echt": "Area for real", "Fläche auf dem Plan": "Area on the plan",
    "Flächen-Rechner": "Area calculator", "DEINE FLÄCHE": "YOUR AREA",
    "DEIN ERGEBNIS": "YOUR RESULT", "Ergebnis": "Result", "Rechnung": "Calculation",
    "Richtung": "Direction", "Beispiele": "Examples", "Tabelle": "Table",
    "Längentabelle": "Length table", "Formeln und Beispiele": "Formulas and examples",
    "Quellen": "Sources", "Quellen:": "Sources:", "Quellen und Aktualität": "Sources and freshness",
    "Fazit": "Conclusion", "Zusammenfassung": "Summary", "Kurz erklärt": "In short",
    "So geht’s": "How it works", "So geht's": "How it works", "so funktioniert’s.": "how it works.",
    "Jetzt berechnen": "Calculate now", "Zum Rechner": "To the calculator",
    "Zum Rechner springen": "Jump to the calculator", "Rechner öffnen": "Open calculator",
    "Zurücksetzen": "Reset", "Ergebnis kopieren": "Copy result",
    "Link teilen": "Share link", "Drucken": "Print", "Lösung:": "Solution:",
    "Lösung anzeigen": "Show solution", "Weiterlesen:": "Read next:",
    "Weiterrechnen": "Keep calculating", "Noch eine Frage?": "Another question?",
    "Fragst du dich das auch?": "Wondering about this too?",
    "Übersicht": "Overview", "Auf dieser Seite": "On this page", "Inhalt": "Contents",
    "Passend dazu": "Related", "Das gibt es noch bei maßklar.": "More from maßklar.",
    "Anzeige": "Advertisement", "Werbeplatz": "Ad space",
    "Im Alltag": "In everyday life", "Ein Beispiel aus der Praxis": "A real-world example",
    "Im Vergleich": "Compared", "Zwei Rechnungen": "Two calculations",
    "Wie lang ist es in echt?": "How long is it for real?",
    "Wie lang wird es auf dem Plan?": "How long will it be on the plan?",
    "Welcher Maßstab ist das?": "Which scale is this?",
    "Wie groß ist die Fläche in echt?": "How big is the area for real?",
    "Wie groß ist eine Fläche?": "How big is an area?",
    "Wie groß ist ein Volumen?": "How big is a volume?",
    "Ich will wissen:": "I want to know:", "Wofür?": "For what?",
    "Jetzt bist du dran.": "Now it is your turn.",
    "Erklärung mit Beispielen, Fazit und Fragen.": "Explanation with examples, conclusion and questions.",
    "Rechner oben, Erklärung und Beispiele darunter.": "Calculator at the top, explanation and examples below.",
    "Alter": "Age", "Annahmen:": "Assumptions:", "Beschlossen": "Decided",
    "Vom Plan in die echte Welt und zurück. Eine Zahl eintippen, um beide Längen zu sehen.": "From the plan to the real world and back. Type one number to see both lengths.",
    "Wie alt bist du, auf den Tag genau? In Jahren, Monaten und Tagen, plus Countdown bis zum nächsten Geburtstag.": "How old are you, to the exact day? In years, months and days, plus a countdown to your next birthday.",
    "H0, Spur N oder 1:72: Aus der echten Länge wird hier die Länge für dein Modell. Zum Beispiel: 12 Meter in echt sind bei 1:87 nur 13,8 cm.": "H0, N gauge or 1:72: turn a real length into the length for your model. For example, 12 metres for real is only 13.8 cm at 1:87.",
    "Rabatt, Erhöhung, Anteil, drei Zahlen, ein Ergebnis. Dauert ein paar Sekunden.": "Discount, increase, share: three numbers, one result. Takes a few seconds.",
    "Größe und Gewicht eintippen, Body-Mass-Index sehen und gleich dazu, wo du damit stehst.": "Type height and weight, see your body mass index and where you stand.",
    "Wie viele Tage sind es noch bis zum Urlaub? Zwei Daten wählen, fertig, mit Wochen, Arbeitstagen und Wochentag.": "How many days until your holiday? Pick two dates, done, with weeks, working days and weekday.",
    "Von 8:00 bis 16:30, minus eine halbe Stunde Pause: Der Rechner zählt deine Arbeitszeit zusammen, auch nachts.": "From 8:00 to 16:30, minus a half-hour break: the calculator adds up your working time, nights included.",
    "Deine Miete steigt mit dem Preisindex. Hier rechnest du die neue Nettokaltmiete aus, mit Rechenweg und den Fristen, die gelten.": "Your rent rises with the price index. Work out the new net cold rent here, with the calculation and the deadlines that apply.",
    "3.500 € brutto im Monat, was bleibt netto übrig? Der Rechner zieht Steuern und Abgaben ab.": "3,500 € gross a month, what is left net? The calculator deducts tax and contributions.",
    "4,5 mal 3,2 Meter, wie viele Quadratmeter sind das? Länge mal Breite, auch für L-Räume, mit Verschnitt und Kosten je m².": "4.5 by 3.2 metres, how many square metres is that? Length times width, also for L-shaped rooms, with waste and cost per m².",
    "Um 7 Uhr aufstehen, wann musst du ins Bett? Der Rechner plant deine Schlafenszeit in 90-Minuten-Schritten.": "Up at 7, when do you need to be in bed? The calculator plans your sleep in 90-minute steps.",
    "Regelbedarf plus Miete minus Einkommen: Schätze, ob dir Grundsicherungsgeld zusteht. Nur ein Richtwert, der Bescheid kommt vom Jobcenter.": "Standard rate plus rent minus income: estimate whether you qualify for basic income support. Only a guide value, the decision comes from the job centre.",
    "Grundsteuerwert mal Messzahl mal Hebesatz: Die Jahressteuer für dein Grundstück, mit Rechenweg und Beispiel.": "Property value times rate times multiplier: the yearly tax for your plot, with calculation and example.",
    "10.000 € für 48 Monate, was kostet das im Monat? Rate, Zinsen und Gesamtkosten, mit Tilgungsplan.": "10,000 € over 48 months, what does that cost a month? Payment, interest and total cost, with repayment plan.",
    "III/V, IV/IV oder IV/IV mit Faktor, was bringt euch beiden mehr Netto im Monat?": "III/V, IV/IV or IV/IV with factor: which gives you both more net pay a month?",
    "3.000 € brutto im Monat, was ist das pro Stunde? Monatsgehalt in Stundenlohn umrechnen, brutto und netto, mit Mindestlohn-Check.": "3,000 € gross a month, what is that per hour? Convert monthly salary to hourly wage, gross and net, with minimum wage check.",
    "603 € Grenze 2026, 633 € ab 2027: Verdienst, Höchststunden, Rentenbeitrag und Arbeitgeberkosten.": "603 € limit in 2026, 633 € from 2027: earnings, maximum hours, pension contribution and employer costs.",
    "Fläche von Zimmern und Grundstücken, mit Verschnitt und Kosten.": "Area of rooms and plots, with waste and costs.",
    "Du musst gar nicht erst auf den Knopf drücken: Sobald du tippst, steht das Ergebnis schon da.": "You do not even need to press a button: as soon as you type, the result is there.",
    "Maßstab berechnen. Einfach, schnell und ohne Mathe-Stress. Ein Produkt von Hastle.": "Calculate scales. Simple, fast and without maths stress. A Hastle product.",
    "Jeder Maßstab hat seine eigene Seite, mit Rechner, Längentabelle und einem Beispiel aus der Praxis. Zurück zum": "Every scale has its own page, with calculator, length table and a real-world example. Back to the",
    ", oder schau dir die": ", or look at the", "an.": ".",
    "Echte Länge = Plan-Länge × Maßstabszahl": "Real length = plan length × scale number",
    "Kleiner als 1 heißt Vergrößerung - z. B. 0,5 für 2:1.": "Smaller than 1 means enlargement, e.g. 0.5 for 2:1.",
    ". So lang ist es in echt.": ". That is how long it is for real.",
    "Maßstab berechnen:": "Calculate a scale:",
    "Maßstab berechnen: so funktioniert’s.": "Calculating a scale: how it works.",
    "Ratgeber: Was ist ein Maßstab? Einfach erklärt": "Guide: What is a scale? Explained simply",
    "Ratgeber: Maßstab berechnen – Schritt für Schritt": "Guide: Calculating a scale, step by step",
    "Maßstab in der technischen Zeichnung": "Scale in technical drawing",
    "Maßstäbe in technischen Zeichnungen regelt die Norm DIN ISO 5455.": "Scales in technical drawings are set by the DIN ISO 5455 standard.",
    "DIN, Deutsches Institut für Normung": "DIN, German Institute for Standardization",
    "Rechner für genau diesen Maßstab, mit Tabelle und Beispielen.": "Calculator for exactly this scale, with table and examples.",
    "Wie lang ist das bei": "How long is that at",
    "Zwei Maßstäbe, eine Strecke": "Two scales, one distance",
    "Länge auf Karte A": "Length on map A", "Maßstab von Karte A": "Scale of map A",
    "Maßstab von Karte B": "Scale of map B", "AUF KARTE B": "ON MAP B",
    "Praxis-Check": "Reality check",
    "Stimmt keiner, ist der Ausdruck vielleicht verkleinert. Dann hilft der": "If none match, the print may be shrunk. Then the",
    "mit dem echten Verhältnis weiter.": "with the real ratio helps.",
    "Ich baue maßklar allein. Kein großes Team. Keine versteckten Kosten. Jeden Rechner prüfe ich mit Beispielen, die ich von Hand nachrechne.": "I build maßklar alone. No big team. No hidden costs. I check every calculator with examples I recalculate by hand.",
    "Ein falscher Rechner ist schlimmer als gar keiner. Findest du einen Fehler, schreib mir an": "A wrong calculator is worse than none. If you find a mistake, write to me at",
    ". Dann fixe ich ihn.": ". Then I will fix it.",
    "Du misst 4 cm auf dem Plan.": "You measure 4 cm on the plan.",
    "Einmal vom Plan in die Wirklichkeit und einmal zurück. Die Rechnung ist immer die gleiche: mal die Maßstabszahl, oder geteilt durch sie.": "Once from the plan into reality and once back. The maths is always the same: times the scale number, or divided by it.",
    "Vom Plan in die Wirklichkeit": "From the plan into reality",
    "Von der Wirklichkeit auf den Plan": "From reality onto the plan",
    "Grundriss-Maßstab lesen": "Reading a floor plan scale",
    "Luftlinie auf der Karte": "Straight-line distance on the map",
    "Maßstab-Übungen mit Lösungen": "Scale exercises with solutions",
    "Maßstab im Grundriss": "Scale in a floor plan",
    "Kartenmaßstab und Luftlinie": "Map scale and straight-line distance",
    "Übungsaufgaben zum Maßstab": "Scale practice tasks",
    "Häufige Fragen zum Maßstab": "Common questions about scales",
    "Zimmer am Grundriss messen": "Measuring rooms on a floor plan",
    "Entfernung auf der Karte messen": "Measuring distance on the map",
    "Maßstab üben wie in der Schule": "Practising scales like at school",
    "1 cm auf dem Plan": "1 cm on the plan",
    "Was hier anders ist:": "What is different here:",
    "Üben: drei schnelle Aufgaben": "Practice: three quick tasks",
    "Beispiele zum Nachrechnen": "Examples to check yourself",
    "Bei einer Fläche nimmst du die Maßstabszahl": "For an area, you take the scale number",
    "mal sich selbst": "times itself", "zweimal": "twice", "dreimal": "three times",
    "Vorsicht, Fläche ist nicht Länge: Die Maßstabszahl kommt": "Careful, area is not length: the scale number appears",
    "Beim Volumen kommt die Maßstabszahl": "For volume, the scale number appears",
    "Von Hastle": "By Hastle", "Veröffentlicht am": "Published on", "Aktualisiert am": "Updated on",
    "Aktualisiert: 10. Dezember 2026": "Updated: 10 December 2026",
    "Mehr": "More", "Weniger": "Less", "Öffnen": "Open", "Schließen": "Close",
    "Zurück": "Back", "Weiter": "Next", "Ja": "Yes", "Nein": "No",
    "Jahr": "year", "Jahre": "years", "Monat": "month", "Monate": "months",
    "Tag": "day", "Tage": "days", "Stunde": "hour", "Stunden": "hours",
    "Minute": "minute", "Minuten": "minutes", "Woche": "week", "Wochen": "weeks",
    "Ergebnis kopiert": "Result copied", "Link kopiert": "Link copied",
    "Bei maßklar findest du": "At maßklar you find",
    "kostenlose Rechner": "free calculators",
    "für Schule, Arbeit und Alltag, vom Maßstab bis zum Brutto-Netto. Du tippst einfach zwei Zahlen ein und siehst das Ergebnis sofort.": "for school, work and everyday life, from scale to gross-net. You just type two numbers and see the result at once.",
    "Wir nutzen Cookies nur, wenn sie nötig sind - zum Beispiel, damit die Rechner deine Eingaben merken und diese Auswahl hier gespeichert wird. Werbung gibt es im Moment nicht. Wir messen nur anonym, wie lange eine Seite offen ist, ohne Cookies und ohne persönliche Daten.": "We only use cookies when they are needed, for example so the calculators remember your inputs and this choice is saved here. There is no advertising right now. We only measure anonymously how long a page stays open, without cookies and without personal data."
  };
  /* Phrase patterns, applied in order when no exact match exists. */
  var PATTERNS = [
    [/^Maßstab (\S+)$/, "Scale $1"],
    [/^Aktualisiert: (\d+)\. (\w+) (\d+)$/, function (m, d, mon, y) {
      var months = { Januar: "January", Februar: "February", "März": "March", April: "April", Mai: "May", Juni: "June", Juli: "July", August: "August", September: "September", Oktober: "October", November: "November", Dezember: "December" };
      return "Updated: " + d + " " + (months[mon] || mon) + " " + y;
    }],
    [/^Veröffentlicht am (\d+)\. (\w+) (\d+)$/, "Published on $1 $2 $3"],
    [/^Aktualisiert am (\d+)\. (\w+) (\d+)$/, "Updated on $1 $2 $3"]
  ];
  /* Word fallback for sentences without an exact entry. Longest first. */
  var WORDS = [
    ["Maßstabsrechner", "scale calculator"], ["Quadratmeter", "square metres"],
    ["Grundsicherungsgeld", "basic income support"], ["Brutto-Netto", "gross-net"],
    ["Steuerklassen", "tax classes"], ["Stundenlohn", "hourly wage"],
    ["Altersrechner", "age calculator"], ["Prozentrechner", "percentage calculator"],
    ["Kreditrechner", "loan calculator"], ["Grundsteuer", "property tax"],
    ["Indexmiete", "index rent"], ["Schlafzyklus", "sleep cycle"],
    ["Arbeitszeit", "working time"], ["Maßstabszahl", "scale number"],
    ["Maßstab", "scale"], ["Rechner", "calculator"], ["Ratgeber", "guide"],
    ["Beispiel", "example"], ["Beispiele", "examples"], ["Ergebnis", "result"],
    ["Berechnung", "calculation"], ["Rechnung", "calculation"],
    ["berechnen", "calculate"], ["berechnet", "calculated"], ["rechnen", "calculate"],
    ["Länge", "length"], ["Fläche", "area"], ["Breite", "width"], ["Höhe", "height"],
    ["Größe", "size"], ["Gewicht", "weight"], ["Entfernung", "distance"],
    ["Karte", "map"], ["Plan", "plan"], ["Modell", "model"], ["Zimmer", "room"],
    ["Wohnung", "flat"], ["Miete", "rent"], ["Gehalt", "salary"], ["Lohn", "wage"],
    ["Steuer", "tax"], ["Kosten", "costs"], ["Preis", "price"], ["Zinsen", "interest"],
    ["Monat", "month"], ["Monate", "months"], ["Jahr", "year"], ["Jahre", "years"],
    ["Woche", "week"], ["Wochen", "weeks"], ["Tage", "days"], ["Stunden", "hours"],
    ["Minuten", "minutes"], ["Geburtstag", "birthday"], ["Alter", "age"],
    ["Frage", "question"], ["Fragen", "questions"], ["Antwort", "answer"],
    ["einfach", "simple"], ["schnell", "fast"], ["kostenlos", "free"],
    ["kostenlose", "free"], ["kostenlosen", "free"], ["genau", "exact"],
    ["echt", "real"], ["echte", "real"], ["echten", "real"], ["wirklich", "really"],
    ["größer", "bigger"], ["kleiner", "smaller"], ["länger", "longer"],
    ["mehr", "more"], ["weniger", "less"], ["alle", "all"], ["jeder", "every"],
    ["jede", "every"], ["viele", "many"], ["zwei", "two"], ["drei", "three"],
    ["erste", "first"], ["zweite", "second"], ["nächste", "next"],
    ["und", "and"], ["oder", "or"], ["aber", "but"], ["weil", "because"],
    ["wenn", "when"], ["dann", "then"], ["auch", "also"], ["noch", "still"],
    ["schon", "already"], ["nur", "only"], ["sehr", "very"], ["gut", "good"],
    ["wichtig", "important"], ["richtig", "correct"], ["falsch", "wrong"],
    ["neu", "new"], ["neue", "new"], ["alt", "old"], ["groß", "big"], ["klein", "small"],
    ["du", "you"], ["dein", "your"], ["deine", "your"], ["deinem", "your"],
    ["dir", "you"], ["dich", "you"], ["ich", "I"], ["wir", "we"],
    ["ist", "is"], ["sind", "are"], ["wird", "becomes"], ["werden", "become"],
    ["kannst", "can"], ["kann", "can"], ["musst", "must"], ["solltest", "should"],
    ["gibt", "gives"], ["zeigt", "shows"], ["heißt", "means"],
    ["auf", "on"], ["in", "in"], ["im", "in the"], ["am", "on the"],
    ["von", "from"], ["vom", "from the"], ["zu", "to"], ["zum", "to the"],
    ["zur", "to the"], ["mit", "with"], ["ohne", "without"], ["für", "for"],
    ["bei", "at"], ["nach", "after"], ["vor", "before"], ["über", "about"],
    ["unter", "under"], ["zwischen", "between"], ["durch", "through"],
    ["mal", "times"], ["geteilt", "divided"], ["plus", "plus"], ["minus", "minus"],
    ["zusammen", "together"], ["sofort", "immediately"], ["hier", "here"],
    ["dort", "there"], ["oben", "above"], ["unten", "below"],
    ["Schritt", "step"], ["Schritte", "steps"], ["Anleitung", "instructions"],
    ["Erklärung", "explanation"], ["Übung", "exercise"], ["Aufgabe", "task"],
    ["Lösung", "solution"], ["Tabelle", "table"], ["Liste", "list"],
    ["Hinweis", "note"], ["Vorsicht", "careful"], ["Achtung", "attention"]
  ];
  var originals = new WeakMap();
  var current = "de";
  var observer = null;

  function translateText(s) {
    var trimmed = s.trim();
    if (!trimmed) return s;
    if (Object.prototype.hasOwnProperty.call(DICT, trimmed)) {
      return s.replace(trimmed, DICT[trimmed]);
    }
    for (var i = 0; i < PATTERNS.length; i++) {
      var m = trimmed.match(PATTERNS[i][0]);
      if (m) {
        var rep = PATTERNS[i][1];
        var out = typeof rep === "function" ? trimmed.replace(PATTERNS[i][0], rep)
                                           : trimmed.replace(PATTERNS[i][0], rep);
        return s.replace(trimmed, out);
      }
    }
    /* Only run the word fallback on text that looks German, so numbers,
       units and already-English strings stay untouched. */
    if (!/[äöüÄÖÜß]|\b(der|die|das|und|ist|du|dein|mit|für|auf|von|ein|eine|nicht|auch|wird|sind)\b/i.test(trimmed)) return s;
    var out2 = trimmed;
    WORDS.forEach(function (pair) {
      var re = new RegExp("\\b" + pair[0].replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b", "g");
      out2 = out2.replace(re, pair[1]);
    });
    return s.replace(trimmed, out2);
  }

  function walk(root, toEnglish) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (node) {
        var p = node.parentElement;
        if (!p) return NodeFilter.FILTER_REJECT;
        if (p.closest("script, style, noscript, .lang-toggle")) return NodeFilter.FILTER_REJECT;
        return node.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (node) {
      if (!originals.has(node)) originals.set(node, node.nodeValue);
      node.nodeValue = toEnglish ? translateText(originals.get(node)) : originals.get(node);
    });
    /* Attributes people read: placeholder, aria-label, title, alt. */
    var els = root.querySelectorAll ? root.querySelectorAll("[placeholder], [aria-label], [title], img[alt]") : [];
    Array.prototype.forEach.call(els, function (el) {
      if (el.closest(".lang-toggle")) return;
      ["placeholder", "aria-label", "title", "alt"].forEach(function (attr) {
        if (!el.hasAttribute(attr)) return;
        var store = "data-de-" + attr;
        if (!el.hasAttribute(store)) el.setAttribute(store, el.getAttribute(attr));
        el.setAttribute(attr, toEnglish ? translateText(el.getAttribute(store)) : el.getAttribute(store));
      });
    });
  }

  function apply(lang) {
    current = lang === "en" ? "en" : "de";
    document.documentElement.lang = current;
    if (observer) observer.disconnect();
    walk(document.body, current === "en");
    if (!document.titleDe) document.titleDe = document.title;
    document.title = current === "en" ? translateText(document.titleDe) : document.titleDe;
    document.querySelectorAll(".lang-toggle button").forEach(function (btn) {
      var active = btn.getAttribute("data-lang") === current;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    try { localStorage.setItem(KEY, current); } catch (e) { /* private mode */ }
    if (observer) observer.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  function init() {
    var param = new URLSearchParams(location.search).get("lang");
    var saved = null;
    try { saved = localStorage.getItem(KEY); } catch (e) { /* ignore */ }
    document.querySelectorAll(".lang-toggle button").forEach(function (btn) {
      btn.addEventListener("click", function () { apply(btn.getAttribute("data-lang")); });
    });
    /* Calculator results and the overview pill render after load and on
       input; re-translate new text while English is active. */
    observer = new MutationObserver(function (mutations) {
      if (current !== "en") return;
      observer.disconnect();
      mutations.forEach(function (mu) {
        if (mu.type === "characterData") {
          var node = mu.target;
          if (node.parentElement && !node.parentElement.closest("script, style, .lang-toggle")) {
            originals.set(node, node.nodeValue);
            node.nodeValue = translateText(node.nodeValue);
          }
        } else {
          mu.addedNodes.forEach(function (n) {
            if (n.nodeType === 1) walk(n, true);
            else if (n.nodeType === 3 && n.nodeValue.trim()) {
              originals.set(n, n.nodeValue);
              n.nodeValue = translateText(n.nodeValue);
            }
          });
        }
      });
      observer.observe(document.body, { childList: true, subtree: true, characterData: true });
    });
    apply(param === "en" || param === "de" ? param : (saved === "en" ? "en" : "de"));
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
