# -*- coding: utf-8 -*-
"""
Gestionnaire d'accès aux données relationnelles SQLite (Contrainte §3.2).
Contient 2 tables liées et 4 requêtes métiers distinctes.
"""

import sqlite3
import logging
from typing import List, Tuple

DB_PATH = "data/parc_informatique.db"

def initialiser_bdd() -> None:
    """Crée les tables avec contraintes de clé étrangère et nettoie l'ancien schéma."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        cursor.execute("DROP TABLE IF EXISTS interventions")
        cursor.execute("DROP TABLE IF EXISTS equipements")
        
        # Table 1 : Équipements
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS equipements (
                nom TEXT PRIMARY KEY,
                ip TEXT NOT NULL,
                type TEXT,
                etat TEXT
            )
        """)
        
        # Table 2 : Interventions liée (Clé étrangère)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interventions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom_equipement TEXT,
                description TEXT,
                date_declenchement TEXT,
                FOREIGN KEY(nom_equipement) REFERENCES equipements(nom) ON DELETE CASCADE
            )
        """)
        conn.commit()

def inserer_equipement(nom: str, ip: str, type_eq: str, etat: str) -> None:
    """Insère ou remplace un équipement dans la base de données."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO equipements (nom, ip, type, etat) VALUES (?, ?, ?, ?)",
            (nom, ip, type_eq, etat)
        )
        conn.commit()

def inserer_intervention(nom_equipement: str, description: str) -> None:
    """Enregistre un incident en base de données pour l'historique."""
    from datetime import datetime
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO interventions (nom_equipement, description, date_declenchement) VALUES (?, ?, ?)",
            (nom_equipement, description, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()

# --- 4 REQUÊTES MÉTIERS EXIGÉES (§3.2, §4 Sujet A) ---

def requete_historique_interventions(nom_equipement: str) -> List[Tuple]:
    """Requête 1 : Historique complet par équipement."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT date_declenchement, description FROM interventions WHERE nom_equipement = ?", (nom_equipement,))
        return cursor.fetchall()

def requete_equipements_en_panne() -> List[Tuple]:
    """Requête 2 : Équipements en condition critique."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT nom, ip FROM equipements WHERE etat = 'EN_PANNE'")
        return cursor.fetchall()

def requete_compte_par_type() -> List[Tuple]:
    """Requête 3 : Groupement analytique (Statistiques)."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT type, COUNT(*) FROM equipements GROUP BY type")
        return cursor.fetchall()

def requete_interventions_jointure() -> List[Tuple]:
    """Requête 4 : Jointure complexe entre les deux tables."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.nom, e.type, i.description, i.date_declenchement
            FROM equipements e 
            INNER JOIN interventions i ON e.nom = i.nom_equipement
        """)
        return cursor.fetchall()