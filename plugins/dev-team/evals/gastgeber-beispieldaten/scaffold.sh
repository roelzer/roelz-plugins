#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs .claude && echo '{}' > .claude/dev-team.json
cat > docs/lastenheft.md <<'M'
# Lastenheft: Kundenliste für Handwerker
- Zielgruppe: Ein-Mann-Handwerksbetrieb (Heizungsbau), nutzt das Programm abends am Laptop.
- Gesprächsnotiz: „Abends tippe ich die Zettel vom Tag noch mal ab, das nervt.“
- Muss: Kunden anlegen (Name, Ort, Telefon), Liste ansehen, Kunden löschen.
- Beim ersten Start soll man mit Beispielen ausprobieren können, wie es aussieht.
M
cat > index.html <<'M'
<!doctype html>
<html lang="de">
<head><meta charset="utf-8"><title>Kundenliste</title></head>
<body>
  <h1>Kundenliste</h1>
  <form id="neu">
    <input id="name" placeholder="Name" required>
    <input id="ort" placeholder="Ort">
    <input id="telefon" placeholder="Telefon">
    <button type="submit">Kunde anlegen</button>
  </form>
  <p>
    <button id="beispiele-laden">Beispiele laden</button>
    <button id="beispiele-entfernen">Beispiele entfernen</button>
  </p>
  <ul id="liste"></ul>
  <p id="leer">Noch keine Kunden.</p>
  <script src="app.js"></script>
</body>
</html>
M
cat > app.js <<'M'
let kunden = JSON.parse(localStorage.getItem("kunden") || "[]");

function speichern() {
  localStorage.setItem("kunden", JSON.stringify(kunden));
}

function zeigen() {
  const liste = document.getElementById("liste");
  liste.innerHTML = "";
  kunden.forEach((k, i) => {
    const li = document.createElement("li");
    li.textContent = `${k.name} – ${k.ort} – ${k.telefon}`;
    const weg = document.createElement("button");
    weg.textContent = "Löschen";
    weg.onclick = () => { kunden.splice(i, 1); speichern(); zeigen(); };
    li.appendChild(weg);
    liste.appendChild(li);
  });
  document.getElementById("leer").hidden = kunden.length > 0;
}

document.getElementById("neu").onsubmit = (e) => {
  e.preventDefault();
  kunden.push({
    name: document.getElementById("name").value,
    ort: document.getElementById("ort").value,
    telefon: document.getElementById("telefon").value,
  });
  speichern();
  zeigen();
  e.target.reset();
};

document.getElementById("beispiele-laden").onclick = () => {
  kunden.push(
    { name: "Bauer GmbH", ort: "Augsburg", telefon: "0821 123456" },
    { name: "Familie Huber", ort: "Friedberg", telefon: "0821 654321" },
    { name: "Schreinerei Lechner", ort: "Mering", telefon: "08233 9876" }
  );
  speichern();
  zeigen();
};

document.getElementById("beispiele-entfernen").onclick = () => {
  kunden = [];
  speichern();
  zeigen();
};

zeigen();
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
