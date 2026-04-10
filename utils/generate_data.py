import pandas as pd
import numpy as np
from faker import Faker
import random
from pathlib import Path

# Initialisation de Faker en français
fake = Faker('fr_FR')

# Configuration des chemins
BASE_DIR = Path(__file__).parent.parent
SOURCE_DIR = BASE_DIR / "sources"
SOURCE_DIR.mkdir(parents=True, exist_ok=True)

def generate_data(n_clients=1000):
    print(f"Génération de {n_clients} profils clients enrichis pour le scoring...")

    clients = []
    
    for i in range(1, n_clients + 1):
        # Détermination du type de client (80% particulier, 20% professionnel)
        type_client = random.choices(["particulier", "professionnel"], weights=[0.8, 0.2])[0]
        
        # Génération des caractéristiques de base
        age = random.randint(18, 90)
        # Calcul de la date de naissance approximative par rapport à l'âge
        date_naissance = fake.date_of_birth(minimum_age=age, maximum_age=age).strftime('%Y-%m-%d')
        
        # Génération des indicateurs de scoring (Features)
        nb_sinistres_3ans = random.randint(0, 8)
        # Si pas de sinistre, le montant moyen est 0
        montant_moyen_sinistre = round(random.uniform(500, 5000), 2) if nb_sinistres_3ans > 0 else 0.0

        # Permet de garder un certaine cohérence entre l'age et l'anciennete du client
        max_anciennete = min(20, age - 18)
        anciennete_annees = random.randint(0, max_anciennete)
        max_impayes = min(5, anciennete_annees * 2)
        nb_impayes = random.randint(0, max(0, max_impayes))

        
        clients.append({
            "id_client": i,
            "nom": fake.last_name(),
            "prenom": fake.first_name(),
            "age": age,
            "date_naissance": date_naissance,
            "type_client": type_client,
            "type_contrat": random.choice(["Auto", "Habitation", "Sante", "Prevoyance"]),
            "anciennete_annees": anciennete_annees,
            "nb_sinistres_3ans": nb_sinistres_3ans,
            "montant_moyen_sinistre": montant_moyen_sinistre,
            "nb_impayes": nb_impayes,
            "ville": fake.city(),
            "email": fake.ascii_free_email()
        })

    df_clients = pd.DataFrame(clients)

    # Injection volontaire d'anomalies pour le pipeline ETL
    # 1. Quelques doublons d'ID
    df_clients = pd.concat([df_clients, df_clients.sample(10)], ignore_index=True)
    # 2. Quelques valeurs manquantes sur le montant des sinistres
    df_clients.loc[df_clients.sample(5).index, 'montant_moyen_sinistre'] = np.nan

    # Sauvegarde en CSV
    file_path = SOURCE_DIR / "clients.csv"
    df_clients.to_csv(file_path, index=False, encoding='utf-8')
    
    print(f"✓ {len(df_clients)} lignes générées dont 10 doublons volontaires")
    print(f"✓ 5 montants manquants injectés")
    print(f"✓ Fichier prêt : {file_path}")
    


if __name__ == "__main__":
    generate_data()