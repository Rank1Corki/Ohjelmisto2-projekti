import os
import random
from flask import Flask, render_template, jsonify, request
from models.item import Item
from models.room import Room
from models.player import Player
from models.savegame import Save, TALLENNUS_POLKU


app = Flask(__name__)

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

