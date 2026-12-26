from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Connexion à la base de données
connexion = sqlite3.connect("budget.db")
curseur = connexion.cursor()

curseur.execute("""
CREATE TABLE IF NOT EXISTS operations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    categorie TEXT,
    montant REAL,
    date TEXT
)
""")

connexion.commit()
connexion.close()


@app.route("/", methods=["GET", "POST"])
def accueil():
    if request.method == "POST":
        type_operation = request.form["type"]
        categorie = request.form["categorie"]
        montant = request.form["montant"]
        date = request.form["date"]

        connexion = sqlite3.connect("budget.db")
        curseur = connexion.cursor()

        curseur.execute(
            "INSERT INTO operations (type, categorie, montant, date) VALUES (?, ?, ?, ?)",
            (type_operation, categorie, montant, date)
        )

        connexion.commit()
        connexion.close()

        return redirect("/")

    connexion = sqlite3.connect("budget.db")
    curseur = connexion.cursor()

    curseur.execute("SELECT * FROM operations ORDER BY id DESC")
    operations = curseur.fetchall()

    curseur.execute("SELECT SUM(montant) FROM operations WHERE type = 'Revenu'")
    revenus = curseur.fetchone()[0]
    if revenus is None:
        revenus = 0

    curseur.execute("SELECT SUM(montant) FROM operations WHERE type = 'Depense'")
    depenses = curseur.fetchone()[0]
    if depenses is None:
        depenses = 0

    solde = revenus - depenses

    connexion.close()

    return render_template(
        "index.html",
        operations=operations,
        revenus=revenus,
        depenses=depenses,
        solde=solde
    )


@app.route("/supprimer/<int:id>")
def supprimer(id):
    connexion = sqlite3.connect("budget.db")
    curseur = connexion.cursor()

    curseur.execute("DELETE FROM operations WHERE id = ?", (id,))

    connexion.commit()
    connexion.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
