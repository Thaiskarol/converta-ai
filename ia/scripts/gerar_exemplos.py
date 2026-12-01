"""Gera duas planilhas de exemplo para testar /analisar e /comparar."""
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
base = pd.read_csv(RAIZ / "ia" / "dados" / "digital_marketing_campaign_dataset.csv")

# Tira o que o empresário não teria (resultado, vazamento, IDs)
remover = ["CustomerID", "Conversion", "ConversionRate",
           "AdvertisingPlatform", "AdvertisingTool"]
base = base.drop(columns=[c for c in remover if c in base.columns])

pasta = RAIZ / "ia" / "exemplos"
pasta.mkdir(exist_ok=True)

a = base[base["CampaignType"] == "Conversion"].sample(250, random_state=1)
b = base[base["CampaignType"] == "Awareness"].sample(250, random_state=1)

a.to_csv(pasta / "campanha_A.csv", index=False)
b.to_csv(pasta / "campanha_B.csv", index=False)
print("Criados: exemplos/campanha_A.csv e exemplos/campanha_B.csv")
