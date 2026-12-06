import os
import random
from flask import Flask, render_template, jsonify, send_from_directory, request
from models.item import Item
from models.room import Room
from models.player import Player
from models.savegame import Save, TALLENNUS_POLKU


app = Flask(__name__, template_folder="sivusto", static_folder=None)

@app.route("/static/<path:filename>")
def static(filename):
    sivusto_path = os.path.join(app.root_path, "sivusto")
    if os.path.isfile(os.path.join(sivusto_path, filename)):
        return send_from_directory(sivusto_path, filename)
    
    static_path = os.path.join(app.root_path, "static")
    return send_from_directory(static_path, filename)

LÖYDÖT = [
    {
        "nimi": "Kivimurska",
        "paino_kg": 2.0,
        "kategoria": "materiaali",
        "min_syvyys": 1,
        "painokerroin": 50,
        "viesti": "Murskasit kiveä."
    },
    {
        "nimi": "Vanha myrkkytynnyri",
        "paino_kg": 5.0,
        "kategoria": "jate",
        "min_syvyys": 1,
        "painokerroin": 25,
        "viesti": "Löysit vanhan hylätyn kemikaalitynnyrin!"
    },
    {
        "nimi": "Rautamalmi",
        "paino_kg": 4.0,
        "kategoria": "materiaali",
        "min_syvyys": 2,
        "painokerroin": 20,
        "viesti": "Kalliosta paljastuu uusiutuvaan akkutuotantoon sopivaa rautamalmia."
    },
    {
        "nimi": "Litiumsuoni",
        "paino_kg": 1.5,
        "kategoria": "materiaali",
        "min_syvyys": 2,
        "painokerroin": 15,
        "viesti": "Löysit litiumia akkuihin!"
    },
    {
        "nimi": "Kallionäyte",
        "paino_kg": 0.5,
        "kategoria": "tutkimus",
        "min_syvyys": 3,
        "painokerroin": 10,
        "viesti": "Löysit kallioperännäytteen."
    }
]

VASTASUUNNAT = {
    "pohjoinen": "etela",
    "etela": "pohjoinen",
    "ita": "lansi",
    "lansi": "ita",
    "alas": "ylos",
    "ylos": "alas"
}

pelaaja: Player | None = None

def paivita_koordinaatit(pelaaja: Player, suunta: str) -> None:
    if suunta == "pohjoinen":
        pelaaja.y += 1
    elif suunta == "etela":
        pelaaja.y -= 1
    elif suunta == "ita":
        pelaaja.x += 1
    elif suunta == "lansi":
        pelaaja.x -= 1
    elif suunta == "alas":
        pelaaja.syvyys += 1
    elif suunta == "ylos" and pelaaja.syvyys > 1:
        pelaaja.syvyys -= 1





## game state jotta tiedetään kaikki statsit ja onko peli loppunut ja message käytetään sit johonkin 
def get_state(message: str = "", game_over: bool = False) -> dict:
    "pakkaa pelin staten dict jsonia varten"
    if not pelaaja:
        return {
            "started": False,
            "has_save": os.path.exists(TALLENNUS_POLKU),
            "message": message
        }

    room = pelaaja.location
    return {
        "started": True,
        "game_over": game_over,
        "has_save": os.path.exists(TALLENNUS_POLKU),
        "message": message,
        "name": pelaaja.name,
        "age": pelaaja.age,
        "energia": pelaaja.energia,
        "x": pelaaja.x,
        "y": pelaaja.y,
        "syvyys": pelaaja.syvyys,
        "is_base_camp": (pelaaja.x == 0 and pelaaja.y == 0 and pelaaja.syvyys == 1),
        "room_name": room.name,
        "map_view": room.get_map_view(),
        "exits": list(room.exits.keys()),
        "room_item": str(room.item) if room.item else None,
        "inventory": [
            {"name": i.name, "weight": i.weight, "category": i.category}
            for i in pelaaja.items
        ],
        "total_weight": round(pelaaja.get_total_weight(), 1)
    }


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/state", methods=["GET"])
def state():
    return jsonify(get_state("Tervetuloa kaivokselle!"))

@app.route("/api/start", methods=["POST"])
def start_game():
    global pelaaja
    data = request.get_json() or {}
    nimi = data.get("name", "").strip() or "Tutkija"
    
    try:
        ika = int(data.get("age", 20))
        if ika < 12:
            return jsonify({"error": "Anna ikä 12 tai yli."}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "Syötä ikä kokonaislukuna."}), 400

    aloitushuone = Room("Kaivoksen alku/keskipiste [0, 0] Syvyys 1")
    pelaaja = Player(nimi, ika, aloitushuone)
    return jsonify(get_state(f"Tervetuloa tutkimusalueelle, {pelaaja.name}!"))

@app.route("/api/load", methods=["POST"])
def load_game():
    global pelaaja
    ladattu = Save.lataa_peli()
    if not ladattu:
        return jsonify({"error": "Tallennusta ei löytynyt."}), 404

    pelaaja = ladattu
    return jsonify(get_state(f"Tervetuloa takaisin kentälle, {pelaaja.name}!"))

@app.route("/api/move", methods=["POST"])
def move():
    if not pelaaja:
        return jsonify({"error": "Peliä ei ole aloitettu."}), 400

    data = request.get_json() or {}
    suunta = data.get("direction", "").strip().lower()

    if suunta not in VASTASUUNNAT:
        return jsonify(get_state("Tuntematon suunta.")), 400

    if suunta == "ylos" and pelaaja.syvyys == 1 and "ylos" not in pelaaja.location.exits:
        return jsonify(get_state("Olet jo maanpinnalla, et voi kaivaa ylemmäs."))

    if suunta in pelaaja.location.exits:
        pelaaja.move(pelaaja.location.exits[suunta])
        paivita_koordinaatit(pelaaja, suunta)
        return jsonify(get_state("Siirryt jo louhittuun huoneeseen."))

    if pelaaja.energia < 10:
        return jsonify(get_state(f"Lepää, energiasi on {pelaaja.energia}."))

    pelaaja.energia -= 10
    paivita_koordinaatit(pelaaja, suunta)

    uusi_huone = Room(f"Kammio [{pelaaja.x}, {pelaaja.y}] S{pelaaja.syvyys}")
    pelaaja.location.add_exit(suunta, uusi_huone)
    uusi_huone.add_exit(VASTASUUNNAT[suunta], pelaaja.location)

    pelaaja.move(uusi_huone)

    mahdolliset = []

    for loyto in LÖYDÖT:
        if pelaaja.syvyys >= loyto["min_syvyys"]:
            mahdolliset.append(loyto)

    painot = []

    for loyto in mahdolliset:
        painot.append(loyto["painokerroin"])
    saaliit = random.choices(mahdolliset, weights=painot, k=1)
    saalis = saaliit[0]
    uusi_huone.item = Item(saalis["nimi"], saalis["paino_kg"], saalis["kategoria"])

    viesti = saalis["viesti"]
    if suunta == "alas":
        viesti = f"Kaivoit syvemmälle (Syvyys {pelaaja.syvyys})! " + viesti

    return jsonify(get_state(viesti))

@app.route("/api/collect", methods=["POST"])
def collect():
    if not pelaaja:
        return jsonify({"error": "Peliä ei ole aloitettu."}), 400

    esine = pelaaja.collect_item()
    if esine:
        return jsonify(get_state(f"Poimit reppuun: {esine.name} ({esine.weight:.1f} kg)"))
    return jsonify(get_state("Tässä huoneessa ei ole mitään poimittavaa."))

@app.route("/api/rest", methods=["POST"])
def rest():
    if not pelaaja:
        return jsonify({"error": "Peliä ei ole aloitettu."}), 400

    pelaaja.energia = 100
    return jsonify(get_state("Lepäsit tukikohdassa. Energiasi on 100!"))

@app.route("/api/save", methods=["POST"])
def save_game():
    if not pelaaja:
        return jsonify({"error": "Peliä ei ole aloitettu."}), 400

    if Save.tallenna_peli(pelaaja):
        return jsonify(get_state("Peli tallennettu onnistuneesti!"))
    return jsonify(get_state("Tallennus epäonnistui.")), 500

@app.route("/api/check_ending", methods=["POST"])
def check_ending():
    if not pelaaja:
        return jsonify({"error": "Peliä ei ole aloitettu."}), 400

    litium_kpl = sum(1 for item in pelaaja.items if item.name == "Litiumsuoni")
    rauta_kpl = sum(1 for item in pelaaja.items if item.name == "Rautamalmi")
    tynnyri_kpl = sum(1 for item in pelaaja.items if item.name == "Vanha myrkkytynnyri")
    murska_kpl = sum(1 for item in pelaaja.items if item.name == "Kivimurska")
    nayte_kpl = sum(1 for item in pelaaja.items if item.name == "Kallionäyte")

    if litium_kpl >= 1 and rauta_kpl >= 1:
        Save.poista_tallennus_pelin_paattyessa()
        return jsonify(get_state(
            "LOPETUS 1: VIHREÄ ENERGIAVALMENNUS — Sait kerättyä litiumia ja rautamalmia akkutuotantoon!",
            game_over=True
        ))

    if tynnyri_kpl >= 4:
        Save.poista_tallennus_pelin_paattyessa()
        return jsonify(get_state(
            "LOPETUS 2: VESISTÖN PELASTUS — Keräsit ongelmajätetynnyrit ja pelastit alueen vesistöt!",
            game_over=True
        ))

    if nayte_kpl >= 5 and murska_kpl >= 5:
        Save.poista_tallennus_pelin_paattyessa()
        return jsonify(get_state(
            "LOPETUS 3: MAAPERÄTUTKIMUS — Toimitit laboratorioon kattavan sarjan harvinaisia kallionäytteitä!",
            game_over=True
        ))

    return jsonify(get_state("Resurssit ei vielä riitä mihinkään kolmesta tavoitteesta."))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)