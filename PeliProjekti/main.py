import os
import random
from models.item import Item
from models.room import Room
from models.player import Player
from models.savegame import Save

SKRIPTIN_KANSIO = os.path.dirname(os.path.abspath(__file__))
DATA_KANSIO = os.path.join(SKRIPTIN_KANSIO, "data")

INTRO_POLKU = os.path.join(DATA_KANSIO, "intro.txt")
OHJEET_POLKU = os.path.join(DATA_KANSIO, "instructions.txt")
TALLENNUS_POLKU = os.path.join(DATA_KANSIO, "savegame.json")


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

SUUNTA_LYHENTEET = {
    "p": "pohjoinen",
    "e": "etela",
    "i": "ita",
    "l": "lansi",
    "a": "alas",
    "y": "ylos"
}


def alusta_tekstitiedostot() -> None:
    os.makedirs(DATA_KANSIO, exist_ok=True)

    if not os.path.exists(INTRO_POLKU):
        with open(INTRO_POLKU, "w", encoding="utf-8") as f:
            f.write(
                "Olet saapunut kaivokselle ympäristötutkijana.\n"
                "Tavoitteesi on ennallistaa alue ja viedä maaliin yksi kolmesta ratkaisusta:\n"
                " 1. Rakenna aurinkosähköaseman akusto (Litiumsuoni + Rautamalmi)\n"
                " 2. Suojaa pohjavesi keräämällä vaaralliset jätteet (2 kpl Vanha myrkkytynnyri)\n"
                " 3. Ennallista syvänteen luonto (2 kpl Kivimurska + 1 kpl Kallionäyte)\n"
            )

    if not os.path.exists(OHJEET_POLKU):
        with open(OHJEET_POLKU, "w", encoding="utf-8") as f:
            f.write(
                "=== PELIOHJEET ===\n"
                "- Liiku olemassa olevissa huoneissa tai louhi uusia suuntia.\n"
                "- Louhinta kuluttaa 10 yksikköä energiaa ja paljastaa materiaaleja.\n"
                "- Voit levätä palauttaaksesi energiasi tutkimusasemalla.\n"
                "- Muista kerätä maassa olevat materiaalit reppuun ratkaisua varten.\n"
            )



def tarkista_lopetukset(pelaaja: Player) -> bool:
    print("\nValmistaudut poistumaan kaivosalueelta ja raportoimaan tuloksistasi...")
    
    litium_kpl = sum(1 for item in pelaaja.items if item.name == "Litiumsuoni")
    rauta_kpl = sum(1 for item in pelaaja.items if item.name == "Rautamalmi")
    tynnyri_kpl = sum(1 for item in pelaaja.items if item.name == "Vanha myrkkytynnyri")
    murska_kpl = sum(1 for item in pelaaja.items if item.name == "Kivimurska")
    nayte_kpl = sum(1 for item in pelaaja.items if item.name == "Kallionäyte")


    if litium_kpl >= 1 and rauta_kpl >= 1:
        print("\n=======================================================")
        print("LOPETUS 1: VIHREÄ ENERGIAVALMENNUS")
        print("Sait kerättyä akkutuotantoon sopivaa litiumia ja rautamalmia!")
        print("=======================================================")
        Save.poista_tallennus_pelin_paattyessa()
        return True


    if tynnyri_kpl >= 4:
        print("\n======================================================================")
        print("Lopetus 2: VESISTÖN PELASTUS")
        print("Keräsit ongelma jäte tynnyrit luolastosta ja pelastit alueen vesistöt.")
        print("========================================================================")
        Save.poista_tallennus_pelin_paattyessa()
        return True

    if nayte_kpl >= 5 and murska_kpl >= 5  :
        print("\n======================================================================")
        print("LOPETUS 3: MAAPERÄTUTKIMUS JA GEOLOGINEN LÄPIMURTO")
        print("Toimitit laboratorioon kattavan sarjan harvinaisia kallionäytteitä!")
        print("======================================================================")
        Save.poista_tallennus_pelin_paattyessa()
        return True
    
    else:
        print("\nTyö on yhä kesken.")
        print("Reppusi ei sisältänyt riittävästi materiaaleja mihinkään")
        print("kolmesta tavoitteesta.")
        return False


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


def louhi_ja_liiku(pelaaja: Player) -> None:
    if pelaaja.energia < 10:
        print("\nEnergia on liian alhainen heiluttamaan hakkua! Lepää hetki nuotiolla.")
        return

    suunta_syote = input("\nMihin suuntaan haluat liikkua/louhia? (pohjoinen/etela/ita/lansi/alas/ylos): ").strip().lower()
    suunta = SUUNTA_LYHENTEET.get(suunta_syote, suunta_syote)

    if suunta not in VASTASUUNNAT:
        print("Tuntematon suunta.")
        return


    if suunta in pelaaja.location.exits:
        print("\nSiirryt tyhjään jo louhittuun huoneeseen.")
        pelaaja.move(pelaaja.location.exits[suunta])
        paivita_koordinaatit(pelaaja, suunta)
        return

    pelaaja.energia -= 10
    print("\nMurrat reitin eteenpäin")

    paivita_koordinaatit(pelaaja, suunta)
    if suunta == "alas":
        print(f"Kaivoit kuilun syvemmälle! Olet nyt syvyystasolla {pelaaja.syvyys}.")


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



    print(saalis["viesti"])
    

    uusi_huone.item = Item(saalis["nimi"], saalis["paino_kg"], saalis["kategoria"])
    print("Vinkki: Esine jäi maahan.")



def poimi_esine_maasta(pelaaja: Player):
    esine = pelaaja.collect_item()
    if esine:
        print(f"\nPoimit reppuun kohteen: {esine.name} ({esine.weight:.1f} kg)")
    else:
        print("\nTässä huoneessa ei ole mitään poimittavaa.")


def lisaa_esine_manuaalisesti(pelaaja: Player):
    nimi = input("\nKirjoita esineen nimi, jonka haluat heittää reppuun: ").strip()
    if nimi:
        pelaaja.items.append(Item(f"Muistiinpano: {nimi}", 0.1, "muistiinpano"))
        print(f"Muistiinpano '{nimi}' lisätty kenttäpäiväkirjaan.")
    else:
        print("Merkintä ei voi olla tyhjä.")


def nayta_reppu(pelaaja: Player):
    """Tulostaa pelaajan repun."""
    print("\nReppu")
    if not pelaaja.items:
        print("Reppusi on tyhjä.")
    else:
        for indeksi, esine in enumerate(pelaaja.items, 1):
            print(f"{indeksi}. {esine} [{esine.category}]")
        print(f"Yhteispaino: {pelaaja.get_total_weight():.1f} kg")
    print("---------------------------")


def tulosta_tiedot(pelaaja: Player) -> None:
    """Tulostaa pelaajan perustiedot, koordinaatit ja energian."""
    print("\n--- TUTKIJAN TILA ---")
    print(f"Nimi: {pelaaja.name} (Ikä: {pelaaja.age})")
    print(f"Sijainti: {pelaaja.location.name}")
    print(f"Koordinaatit: X={pelaaja.x}, Y={pelaaja.y}, Syvyystaso={pelaaja.syvyys}")
    print(f"Energia: {pelaaja.energia} / 100")
    print("---------------------")


def lepaa(pelaaja: Player) -> None:
    pelaaja.energia = 100
    print("\nLepäsit tukikohdassa. Energiasi on jälleen 100!")


def pyyda_pelaajan_tiedot() -> tuple[str, int]:
    nimi = input("\nAnna tutkijan nimi: ").strip()
    if not nimi:
        nimi = "Tutkija"

    while True:
        try:
            ika = int(input("Anna ikä: "))
            if ika < 12:
                print("Anna ikä 12 tai yli")
                continue
            return nimi, ika
        except ValueError:
            print("Syötä ikä kokonaislukuna.")


def main() -> None:
    alusta_tekstitiedostot()
    print(Save.lue_tiedosto(INTRO_POLKU))

    pelaaja = None
    aloitushuone = Room("Kaivoksen alku/keskipiste [0, 0] Syvyys 1")

    # Kysytään haluaako pelaaja käyttää vanhaa tallennusta
    if os.path.exists(TALLENNUS_POLKU):
        valinta = input("\nKäytetäänkö vanhaa tallenusta (kylla/ei): ").strip().lower()
        if valinta in ("k", "kylla", "y"):
            pelaaja = Save.lataa_peli()
            if pelaaja:
                print(f"\nTervetuloa takaisin kentälle, {pelaaja.name}!")

    # Jos ei ole vanhaa tallenusta
    if not pelaaja:
        nimi, ika = pyyda_pelaajan_tiedot()
        pelaaja = Player(nimi, ika, aloitushuone)
        print(f"\nTervetuloa tutkimusalueelle, {pelaaja.name}!")

    print("\n" + Save.lue_tiedosto(OHJEET_POLKU))

    # Pääsilmukka
    while True:
        nykyinen = pelaaja.location
        print("\n==========================================")
        print(f"SIJAINTI: {nykyinen.name}")
        print(nykyinen.get_map_view())
        if nykyinen.item:
            print(f"Havaitset kohteessa: {nykyinen.item.name} ({nykyinen.item.weight:.1f} kg)")
        print(f"Energia: {pelaaja.energia} / 100")
        print("==========================================")

        print("1. Louhi (Liiku / Kaiva)")
        print("2. Collect item")
        print("3. Tarkastele inventory")
        print("4. Katso tilanne ja koordinaatit")
        print("5. Lepää ja palauta energia")
        print("6. Tallenna peli")
        print("7. Tarkista lopetus vaatimukset")
        print("8. Poistu kaivoksesta")

        valinta = input("1-8: ").strip()

        match valinta:
            case "1":
                louhi_ja_liiku(pelaaja)
            case "2":
                poimi_esine_maasta(pelaaja)
            case "3":
                nayta_reppu(pelaaja)
            case "4":
                tulosta_tiedot(pelaaja)
            case "5":
                lepaa(pelaaja)
            case "6":
                Save.tallenna_peli(pelaaja)
            case "7":
                tarkista_lopetukset(pelaaja)
            case "8":
                print(f"Hei hei {pelaaja.name}")
                break
            case _:
                print("Valitse numero väliltä 1-8.")


if __name__ == "__main__":
    main()