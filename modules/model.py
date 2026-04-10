from abc import ABC, abstractmethod
from datetime import datetime
import json
from dataclasses import dataclass, asdict
from pathlib import Path

BASE = Path(__file__).parent.parent
json_path = BASE/"config"/"scoring_config.json"

@dataclass
class ScoreResult:
    score_global    :float
    composantes     :dict
    decision        :str
    taux_surprime   :float
    timestamp       :datetime

    def to_dict(self) -> dict :
        data = asdict(self)
        data["timestamp"] = str(data["timestamp"])
        return data

    def to_json(self) -> str :
        return json.dumps(self.to_dict(),ensure_ascii=False)    
    

class Client(ABC):
    def __init__(self, id_client,nom,prenom,age,
                 type_client,date_naissance,type_contrat,
                 anciennete_annees,nb_sinistres_3ans,
                 montant_moyen_sinistre,nb_impayes,ville,email ):
        self.id_client = id_client
        self.nom = nom
        self.prenom = prenom
        self.age = age
        self.type_client = type_client 
        self.date_naissance = date_naissance
        self.type_contrat = type_contrat
        self.anciennete_annees = anciennete_annees
        self.nb_sinistres_3ans = nb_sinistres_3ans
        self.montant_moyen_sinistre = montant_moyen_sinistre
        self.nb_impayes = nb_impayes
        self.ville = ville
        self.email = email

    @abstractmethod
    def calculer_score(self,config_dict:dict):
        pass

    def get_decision(self, score : float, config_dict:dict) -> tuple[str,float]:

        if score <= config_dict["seuils_decision"]["accepte"]:
            return ("accepté",0.0)       
        if score <= config_dict["seuils_decision"]["surprime"]:
            for interval, taux in config_dict["surprime_taux"].items():
                interval_min, interval_max = interval.split("-")
                interval_min = float(interval_min)
                interval_max = float(interval_max)
                if interval_min < score <= interval_max:
                    return ("surprime",taux)  
             
        return ("refusé",0.0)
    
    def to_dict(self) -> dict :
        data = self.__dict__.copy()
        if isinstance(data.get("date_naissance"),datetime):
            data["date_naissance"] = str(data["date_naissance"])
        return data
    
    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"id={self.id_client}, "
            f"nom={self.nom}, "
            f"age={self.age}, "
            f"contrat={self.type_contrat})"
        )

    def from_dict(cls, data:dict) -> "Client":
        type_client = data.get("type_client","particulier")
        if type_client == "professionnel":
            return ClientProfessionnel(**data)
        else:
            return ClientParticulier(**data)

class ClientProfessionnel(Client):
    pass

class ClientParticulier(Client):
    pass
