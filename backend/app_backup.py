from flask import Flask, render_template, request
import sqlite3

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static"
)


def get_db_connection():
    connection = sqlite3.connect("database/s9_garments.db")
    connection.row_factory = sqlite3.Row
    return connection


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        mobile = request.form["mobile"].strip()

        connection = get_db_connection()

        try:
            connection.execute(
                "INSERT INTO customers (name, mobile) VALUES (?, ?)",
                (name, mobile)
            )

            connection.commit()

            return render_template("success.html", name=name)

        except sqlite3.IntegrityError:
            return "This mobile number is already registered!"

        finally:
            connection.close()

    return render_template("register.html")


@app.route("/loyalty")
def loyalty():
    return render_template("loyalty.html")


if __name__ == "__main__":
    app.run(debug=True)
