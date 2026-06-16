import json
import os
import sqlite3
from pathlib import Path


DB_PATH = Path(os.getenv("PET_SIGNAL_DB_PATH", Path(__file__).resolve().parents[2] / "petsignal.db"))


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript(
            """
            create table if not exists pets (
                id integer primary key autoincrement,
                name text not null,
                species text not null default 'cat',
                age text,
                sex text,
                neutered text,
                history text,
                normal_litter_count integer default 3,
                created_at text default current_timestamp
            );

            create table if not exists daily_records (
                id integer primary key autoincrement,
                pet_id integer not null,
                record_date text not null,
                food text not null,
                water text not null,
                litter_count integer not null,
                urine_size text not null,
                energy text not null,
                vomit text not null,
                note text,
                risk_json text,
                daily_report text,
                doctor_report text,
                created_at text default current_timestamp,
                foreign key (pet_id) references pets(id)
            );
            """
        )


def row_to_dict(row):
    return dict(row) if row else None


def create_pet(data):
    with get_conn() as conn:
        cur = conn.execute(
            """
            insert into pets (name, species, age, sex, neutered, history, normal_litter_count)
            values (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("name", "").strip(),
                data.get("species", "cat"),
                data.get("age", ""),
                data.get("sex", ""),
                data.get("neutered", ""),
                data.get("history", ""),
                int(data.get("normal_litter_count") or 3),
            ),
        )
        pet_id = cur.lastrowid
        row = conn.execute("select * from pets where id = ?", (pet_id,)).fetchone()
        return row_to_dict(row)


def list_pets():
    with get_conn() as conn:
        return [row_to_dict(row) for row in conn.execute("select * from pets order by id desc")]


def get_pet(pet_id):
    with get_conn() as conn:
        return row_to_dict(conn.execute("select * from pets where id = ?", (pet_id,)).fetchone())


def delete_pet(pet_id):
    with get_conn() as conn:
        existing = conn.execute("select id from pets where id = ?", (pet_id,)).fetchone()
        if not existing:
            return False
        conn.execute("delete from daily_records where pet_id = ?", (pet_id,))
        conn.execute("delete from pets where id = ?", (pet_id,))
        return True


def get_records(pet_id, limit=20):
    with get_conn() as conn:
        rows = conn.execute(
            "select * from daily_records where pet_id = ? order by record_date desc, id desc limit ?",
            (pet_id, limit),
        ).fetchall()
        records = [row_to_dict(row) for row in rows]
        for record in records:
            if record.get("risk_json"):
                record["risk"] = json.loads(record["risk_json"])
        return records


def create_record(data, risk, daily_report, doctor_report):
    with get_conn() as conn:
        cur = conn.execute(
            """
            insert into daily_records (
                pet_id, record_date, food, water, litter_count, urine_size, energy, vomit,
                note, risk_json, daily_report, doctor_report
            )
            values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(data["pet_id"]),
                data["record_date"],
                data["food"],
                data["water"],
                int(data["litter_count"]),
                data["urine_size"],
                data["energy"],
                data["vomit"],
                data.get("note", ""),
                json.dumps(risk, ensure_ascii=False),
                daily_report,
                doctor_report,
            ),
        )
        record_id = cur.lastrowid
        record = row_to_dict(conn.execute("select * from daily_records where id = ?", (record_id,)).fetchone())
        if record and record.get("risk_json"):
            record["risk"] = json.loads(record["risk_json"])
        return record


def get_record(record_id):
    with get_conn() as conn:
        record = row_to_dict(conn.execute("select * from daily_records where id = ?", (record_id,)).fetchone())
        if record and record.get("risk_json"):
            record["risk"] = json.loads(record["risk_json"])
        return record
