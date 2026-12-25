
from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3
import os
import psycopg
from psycopg.rows import dict_row

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static"
)

app.secret_key = os.getenv("SECRET_KEY", "s9-development-key")
DATABASE_URL = os.getenv("DATABASE_URL")


def get_db_connection():
    if DATABASE_URL:
        url = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        return psycopg.connect(url, row_factory=dict_row)

    connection = sqlite3.connect("database/s9_garments.db")
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_db_connection()

    try:
        if DATABASE_URL:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    mobile TEXT NOT NULL UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        else:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    mobile TEXT NOT NULL UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

        connection.commit()
    finally:
        connection.close()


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
            if DATABASE_URL:
                connection.execute(
                    "INSERT INTO customers (name, mobile) VALUES (%s, %s)",
                    (name, mobile)
                )
                cursor = connection.execute(
                    "SELECT id FROM customers WHERE mobile = %s",
                    (mobile,)
                )
            else:
                connection.execute(
                    "INSERT INTO customers (name, mobile) VALUES (?, ?)",
                    (name, mobile)
                )
                cursor = connection.execute(
                    "SELECT id FROM customers WHERE mobile = ?",
                    (mobile,)
                )

            connection.commit()

            customer = cursor.fetchone()
            session["customer_id"] = customer["id"]

            return render_template("success.html", name=name)

        except (sqlite3.IntegrityError, psycopg.IntegrityError):
            connection.rollback()
            return "This mobile number is already registered!"

        finally:
            connection.close()

    return render_template("register.html")


@app.route("/loyalty")
def loyalty():
    customer_id = session.get("customer_id")

    if not customer_id:
        return redirect(url_for("register"))

    connection = get_db_connection()

    try:
        if DATABASE_URL:
            customer = connection.execute(
                "SELECT * FROM customers WHERE id = %s",
                (customer_id,)
            ).fetchone()
        else:
            customer = connection.execute(
                "SELECT * FROM customers WHERE id = ?",
                (customer_id,)
            ).fetchone()

        if not customer:
            session.clear()
            return redirect(url_for("register"))

        return render_template(
            "loyalty.html",
            customer=customer
        )

    finally:
        connection.close()


create_table()


if __name__ == "__main__":
    app.run(debug=True)

