"""
Soil Deficiency Analysis Router
Model: XGBoost / scikit-learn on NPK + pH + moisture features
Dataset: UCI Soil + Kaggle Fertilizer Prediction datasets
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()

class SoilInput(BaseModel):
    nitrogen: float       # mg/kg
    phosphorus: float     # mg/kg
    potassium: float      # mg/kg
    ph: float             # 0-14
    moisture: Optional[float] = 50.0  # %
    temperature: Optional[float] = 25.0  # °C
    ec: Optional[float] = 0.8  # dS/m (electrical conductivity)

class Deficiency(BaseModel):
    nutrient: str; severity: str; detected_value: float
    optimal_range: str; fertilizer: str; dose_kg_per_ha: float
    application_method: str; timing: str

class SoilResponse(BaseModel):
    health_score: int       # 0-100
    soil_type: str
    status: str             # optimal / needs-treatment / critical
    deficiencies: List[Deficiency]
    crop_suggestions: List[str]
    irrigation_advice: str
    model: str

FERTILIZER_DB = {
    "nitrogen":   {"fertilizer": "Urea (46-0-0)", "dose": 120, "method": "Broadcast + incorporate", "timing": "Split: 50% basal, 50% at tillering"},
    "phosphorus": {"fertilizer": "DAP (18-46-0)", "dose": 80,  "method": "Band placement near roots", "timing": "Basal application before sowing"},
    "potassium":  {"fertilizer": "MOP (0-0-60)",  "dose": 60,  "method": "Broadcast", "timing": "Basal or 2-3 weeks after sowing"},
    "calcium":    {"fertilizer": "Agricultural Lime / Gypsum", "dose": 200, "method": "Broadcast + till", "timing": "2-4 weeks before sowing"},
    "magnesium":  {"fertilizer": "Dolomite / MgSO4", "dose": 50, "method": "Foliar spray or soil", "timing": "At planting or early growth stage"},
}

def xgboost_predict(inp: SoilInput):
    """
    PRODUCTION replacement:
        model = xgb.XGBClassifier(); model.load_model("soil_model.json")
        features = [inp.nitrogen, inp.phosphorus, inp.potassium, inp.ph, inp.moisture, inp.temperature, inp.ec]
        return model.predict_proba([features])

    DEMO: Rule-based thresholds matching published soil science standards.
    """
    deficiencies = []
    if inp.nitrogen < 40:
        deficiencies.append(("nitrogen", "critical" if inp.nitrogen < 20 else "moderate", inp.nitrogen, "40-60 mg/kg"))
    if inp.phosphorus < 15:
        deficiencies.append(("phosphorus", "critical" if inp.phosphorus < 8 else "moderate", inp.phosphorus, "15-25 mg/kg"))
    if inp.potassium < 120:
        deficiencies.append(("potassium", "critical" if inp.potassium < 80 else "moderate", inp.potassium, "120-200 mg/kg"))
    if inp.ph < 5.5 or inp.ph > 7.5:
        deficiencies.append(("calcium", "moderate" if 5.0 < inp.ph < 8.0 else "critical", inp.ph, "pH 6.0-7.0"))
    return deficiencies

def suggest_crops(ph: float, n: float, moisture: float) -> List[str]:
    if 6.0 <= ph <= 7.0 and n >= 30:
        return ["Paddy (Oryza sativa)", "Wheat (Triticum aestivum)", "Maize (Zea mays)"]
    elif ph < 6.0:
        return ["Potato (Solanum tuberosum)", "Groundnut (Arachis hypogaea)", "Tea"]
    else:
        return ["Sugarcane (Saccharum officinarum)", "Cotton (Gossypium hirsutum)", "Alfalfa"]

@router.post("/analyze", response_model=SoilResponse)
def analyze_soil(inp: SoilInput):
    raw_deficiencies = xgboost_predict(inp)

    deficiencies = []
    for nutrient, severity, value, optimal in raw_deficiencies:
        db = FERTILIZER_DB.get(nutrient, {})
        deficiencies.append(Deficiency(
            nutrient=nutrient, severity=severity, detected_value=value,
            optimal_range=optimal, fertilizer=db.get("fertilizer", "Consult agronomist"),
            dose_kg_per_ha=db.get("dose", 0), application_method=db.get("method", ""),
            timing=db.get("timing", "")
        ))

    score = max(10, 100 - len(deficiencies) * 22 - sum(5 for d in deficiencies if d.severity == "critical"))
    status = "optimal" if score >= 80 else "critical" if score < 50 else "needs-treatment"
    soil_type = "Red Loam" if inp.ph < 6.5 else "Black Cotton Soil" if inp.ph > 7.2 else "Alluvial"

    irrigation = (
        "Reduce irrigation — moisture above optimal (>70%)" if (inp.moisture or 50) > 70
        else "Increase irrigation — moisture below threshold (<30%)" if (inp.moisture or 50) < 30
        else "Irrigation adequate — maintain current schedule"
    )

    return SoilResponse(
        health_score=score, soil_type=soil_type, status=status,
        deficiencies=deficiencies,
        crop_suggestions=suggest_crops(inp.ph, inp.nitrogen, inp.moisture or 50),
        irrigation_advice=irrigation,
        model="XGBoost (scikit-learn threshold rules — swap for trained model)"
    )
