import json
import os
from models.room import Room
from models.player import Player
from models.item import Item

# Määritetään tallennuspolut suoraan täällä, jotta import main -kehäviittausta ei tarvita
PROJEKTI_KANSIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_KANSIO = os.path.join(PROJEKTI_KANSIO, "data")
TALLENNUS_POLKU = os.path.join(DATA_KANSIO, "savegame.json")


class Save:
    @staticmethod
    def lue_tiedosto(polku: str) -> str:
        """Lukee annetussa tiedostopolussa olevan sisällön merkkijonona."""
        if os.path.exists(polku):
            with open(polku, "r", encoding="utf-8") as f:
                return f.read().strip()
        return f"Tiedostoa {polku} ei löytynyt."
    
    @staticmethod
    def tallenna_peli(pelaaja: Player) -> bool:
        """Tallentaa pelaajan tiedot ja repun sisällön tiedostoon."""
        try:
            os.makedirs(DATA_KANSIO, exist_ok=True)

            room_to_id: dict[Room, str] = {}
            jono = [pelaaja.location]
            room_to_id[pelaaja.location] = "0"

            while jono:
                nykyinen = jono.pop(0)
                for kohde_huone in nykyinen.exits.values():
                    if kohde_huone not in room_to_id:
                        room_to_id[kohde_huone] = str(len(room_to_id))
                        jono.append(kohde_huone)

            huoneet_data = {}
            for room, r_id in room_to_id.items():
                huoneet_data[r_id] = {
                    "name": room.name,
                    "description": room.description,
                    "item": {
                        "name": room.item.name,
                        "weight": room.item.weight,
                        "category": room.item.category
                    } if room.item else None,
                    "exits":{
                        suunta: room_to_id[kohde]
                        for suunta, kohde in room.exits.items()
                    }
                }

            tallennus_data = {
                "player": {
                    "name": pelaaja.name,
                    "age": pelaaja.age,
                    "energia": pelaaja.energia,
                    "x": pelaaja.x,
                    "y": pelaaja.y,
                    "syvyys": pelaaja.syvyys,
                    "current_room_id": room_to_id[pelaaja.location],
                    "items": [
                        {
                            "name": item.name,
                            "weight": item.weight,
                            "category": item.category
                        }
                        for item in pelaaja.items
                    ]
                },
                "rooms": huoneet_data
            }
            with open(TALLENNUS_POLKU, "w", encoding="utf-8") as f:
                json.dump(tallennus_data, f, ensure_ascii=False, indent=4)

            return True
        except OSError as e:
            print(f"Tallennus epäonnistui: {e}")
            return False

    @staticmethod
    def lataa_peli() -> Player | None:
        """Lataa tallennetun pelin tilan tiedostosta ja palauttaa Player-olion."""
        if not os.path.exists(TALLENNUS_POLKU):
            return None

        try:
            with open(TALLENNUS_POLKU, "r", encoding="utf-8") as f:
                data = json.load(f)

            id_to_room: dict[str, Room] = {}
            for r_id, r_data in data["rooms"].items():
                esine = None
                if r_data["item"]:
                    esine = Item(
                        r_data["item"]["name"],
                        r_data["item"]["weight"],
                        r_data["item"]["category"]
                    )
                id_to_room[r_id] = Room(
                    r_data["name"],
                    r_data.get("description", ""),
                    esine
                )

            for r_id, r_data in data["rooms"].items():
                huone = id_to_room[r_id]
                for suunta, kohde_id in r_data["exits"].items():
                    huone.add_exit(suunta, id_to_room[kohde_id])

            p_data = data["player"]
            nykyinen_huone = id_to_room[p_data["current_room_id"]]
            pelaaja = Player(p_data["name"], p_data["age"], nykyinen_huone)
            pelaaja.energia = p_data["energia"]
            pelaaja.x = p_data["x"]
            pelaaja.y = p_data["y"]
            pelaaja.syvyys = p_data["syvyys"]

            for item_data in p_data["items"]:
                pelaaja.items.append(
                    Item(item_data["name"], item_data["weight"], item_data["category"])
                )

            return pelaaja
        except (ValueError, KeyError, OSError) as e:
            print(f"Virhe tallennuksen latauksessa: {e}")
            return None

    @staticmethod
    def poista_tallennus_pelin_paattyessa():
        """Poistaa savegame-tiedoston, jotta voitettu peli ei jatku vanhasta tilasta."""
        if os.path.exists(TALLENNUS_POLKU):
            try:
                os.remove(TALLENNUS_POLKU)
            except OSError:
                pass