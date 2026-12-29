#!/usr/bin/env python3
"""
REST API za bazu prehrambenih proizvoda.
Pokretanje: python api.py --db data/proizvodi.db

Kod je nastao uz pomoć alata Claude Code (Claude Opus 5.6), vidi docs/AI_DNEVNIK.md.
"""
import argparse
import os

from flask import Flask, jsonify, request
from sqlalchemy import MetaData, Table, create_engine, delete, insert, select, update

parser = argparse.ArgumentParser(description="REST API za bazu prehrambenih proizvoda")
parser.add_argument("--db", type=str, required=True, help="putanja do SQLite baze")
parser.add_argument("--port", type=int, default=5050, help="port na kojem API radi")
args = parser.parse_args()

if not os.path.exists(args.db):
    parser.error("baza ne postoji: " + args.db)

# Stupce i ključeve tablica čitamo iz same baze, pa ih ne moramo ponovno opisivati
engine = create_engine("sqlite:///" + args.db)
metadata = MetaData()
t_proizvodi = Table("proizvodi", metadata, autoload_with=engine)
t_cijene = Table("cijene", metadata, autoload_with=engine)
t_aditivi = Table("aditivi", metadata, autoload_with=engine)
t_proizvod_aditiv = Table("proizvod_aditiv", metadata, autoload_with=engine)

app = Flask(__name__)
app.json.ensure_ascii = False  # da se slova č, ć, đ, š i ž normalno prikazuju
app.json.sort_keys = False     # da stupci ostanu istim redom kao u bazi


def procitaj(upit):
    """ Izvršava upit i vraća listu rječnika, po jedan za svaki redak. """
    retci = []
    with engine.connect() as conn:
        for redak in conn.execute(upit).mappings():
            retci.append(dict(redak))
    return retci


def pronadi_proizvod(ean):
    """ Vraća jedan proizvod ili None ako ne postoji. """
    retci = procitaj(select(t_proizvodi).where(t_proizvodi.c.ean == ean))
    if len(retci) == 0:
        return None
    return retci[0]


@app.route("/proizvodi", methods=["GET"])
def popis_proizvoda():
    kategorija = request.args.get("kategorija")
    nutriscore = request.args.get("nutriscore")
    limit = request.args.get("limit", 20, type=int)

    upit = select(t_proizvodi)
    if kategorija:
        upit = upit.where(t_proizvodi.c.kategorija == kategorija)
    if nutriscore:
        upit = upit.where(t_proizvodi.c.nutriscore == nutriscore.lower())
    return jsonify(procitaj(upit.limit(limit)))


@app.route("/proizvodi/<ean>", methods=["GET"])
def jedan_proizvod(ean):
    proizvod = pronadi_proizvod(ean)
    if proizvod is None:
        return jsonify({"greska": "Proizvod ne postoji"}), 404

    proizvod["cijene"] = procitaj(select(t_cijene).where(t_cijene.c.ean == ean))
    proizvod["aditivi"] = procitaj(
        select(t_aditivi).join(t_proizvod_aditiv).where(t_proizvod_aditiv.c.ean == ean))
    return jsonify(proizvod)


@app.route("/proizvodi", methods=["POST"])
def dodaj_proizvod():
    podaci = request.json
    if not podaci.get("ean") or not podaci.get("naziv"):
        return jsonify({"greska": "Obavezni su ean i naziv"}), 400
    if pronadi_proizvod(podaci["ean"]) is not None:
        return jsonify({"greska": "Proizvod već postoji"}), 409

    # Uzimamo samo stupce koje tablica ima, a ono što nije poslano ostaje prazno
    novi = {}
    for stupac in t_proizvodi.columns.keys():
        novi[stupac] = podaci.get(stupac)

    with engine.connect() as conn:
        conn.execute(insert(t_proizvodi).values(novi))
        conn.commit()
    return jsonify(novi), 201


@app.route("/proizvodi/<ean>", methods=["PUT"])
def izmijeni_proizvod(ean):
    if pronadi_proizvod(ean) is None:
        return jsonify({"greska": "Proizvod ne postoji"}), 404

    # Barkod je ključ proizvoda, pa se ne može mijenjati
    podaci = request.json
    izmjene = {}
    for stupac in t_proizvodi.columns.keys():
        if stupac in podaci and stupac != "ean":
            izmjene[stupac] = podaci[stupac]
    if len(izmjene) == 0:
        return jsonify({"greska": "Nema podataka za izmjenu"}), 400

    with engine.connect() as conn:
        conn.execute(update(t_proizvodi).where(t_proizvodi.c.ean == ean).values(izmjene))
        conn.commit()
    return jsonify(pronadi_proizvod(ean))


@app.route("/proizvodi/<ean>", methods=["DELETE"])
def obrisi_proizvod(ean):
    if pronadi_proizvod(ean) is None:
        return jsonify({"greska": "Proizvod ne postoji"}), 404

    # Prvo brišemo retke koji pokazuju na proizvod, a tek onda sam proizvod
    with engine.connect() as conn:
        conn.execute(delete(t_cijene).where(t_cijene.c.ean == ean))
        conn.execute(delete(t_proizvod_aditiv).where(t_proizvod_aditiv.c.ean == ean))
        conn.execute(delete(t_proizvodi).where(t_proizvodi.c.ean == ean))
        conn.commit()
    return "", 204


@app.route("/aditivi/<e_broj>", methods=["GET"])
def jedan_aditiv(e_broj):
    e_broj = e_broj.lower()
    retci = procitaj(select(t_aditivi).where(t_aditivi.c.e_broj == e_broj))
    if len(retci) == 0:
        return jsonify({"greska": "Aditiv ne postoji"}), 404

    aditiv = retci[0]
    aditiv["proizvodi"] = procitaj(
        select(t_proizvodi.c.ean, t_proizvodi.c.naziv, t_proizvodi.c.marka)
        .join(t_proizvod_aditiv).where(t_proizvod_aditiv.c.e_broj == e_broj))
    return jsonify(aditiv)


if __name__ == "__main__":
    app.run(port=args.port)
