import streamlit as st # type: ignore
from typing import Any

# ==========================================
# PART 1: STANDARD CONTRACEPTION ENGINE
# ==========================================
def calculate_scores(inputs):
    scores = { "CHC": 1, "POP": 1, "DMPA": 1, "IMP": 1, "LNG-IUS": 1, "Cu-IUD": 1 }
    notes = []

    def set_score(method, new_score, reason):
        if new_score > scores[method]:
            scores[method] = new_score
            if f"**{method}** set to **{new_score}**: {reason}" not in notes:
                notes.append(f"**{method}** set to **{new_score}**: {reason}")

    is_init = inputs.get('is_initiation', True)

    # --- 1. PERSONAL ---
    # Updated Age Logic to handle Age 18-19 nuance
    if inputs['age_group'] == "Menarche to <18 years":
        # Score 2 for IUDs (expulsion) and DMPA (bone density)
        for m in ["Cu-IUD", "LNG-IUS", "DMPA"]: set_score(m, 2, "Age <18")

    elif inputs['age_group'] == "18 to <20 years":
        # Score 2 for IUDs (expulsion) only. DMPA is safe (Score 1).
        set_score("Cu-IUD", 2, "Age <20")
        set_score("LNG-IUS", 2, "Age <20")

    elif inputs['age_group'] == ">40–45 years":
        set_score("CHC", 2, "Age >40-45")
    elif inputs['age_group'] == ">45 years":
        set_score("CHC", 2, "Age >45")
        set_score("DMPA", 2, "Age >45")

    if inputs['bariatric'] != "No":
        if inputs['bariatric'] == "Yes (BMI ≥30–34.9)":
            set_score("CHC", 2, "Bariatric (BMI 30-34.9)")
        elif inputs['bariatric'] == "Yes (BMI ≥35)":
            set_score("CHC", 3, "Bariatric (BMI ≥35)")
            set_score("DMPA", 2, "Bariatric (BMI ≥35)")
    else:
        # Only check current BMI if Bariatric is "No"
        if inputs['current_bmi'] == "BMI ≥30–34.9":
            set_score("CHC", 2, "BMI 30-34.9")
        elif inputs['current_bmi'] == "BMI ≥35":
            set_score("CHC", 3, "BMI ≥35")
            set_score("DMPA", 2, "BMI ≥35")

    # Updated Smoking Logic
    if inputs['smoking'] == "Age <35 and smoker":
        set_score("CHC", 2, "Smoker <35")
    elif inputs['smoking'] == "Age ≥35 (<15 cigs/day)":
        set_score("CHC", 3, "Smoker ≥35 (<15)")
    elif inputs['smoking'] == "Age ≥35 (≥15 cigs/day)":
        set_score("CHC", 4, "Smoker ≥35 (≥15)")
    elif inputs['smoking'] == "Age ≥35 Stopped smoking <1 year":
        set_score("CHC", 3, "Stopped <1y")
    elif inputs['smoking'] == "Age ≥35 Stopped smoking ≥1 year":
        set_score("CHC", 2, "Stopped ≥1y")

    # --- 2. REPRODUCTIVE ---
    pp = inputs['postpartum']
    if pp == "0 to <3 weeks (With VTE risks)":
        set_score("CHC", 4, "PP <3w (VTE Risk)")
        set_score("DMPA", 3, "PP <3w (VTE Risk)")
    elif pp == "0 to <3 weeks (No VTE risks)":
        set_score("CHC", 3, "PP <3w (No Risk)")
        set_score("DMPA", 2, "PP <3w (No Risk)")
    elif pp == "3 weeks to <6 weeks (With VTE risks)":
        set_score("CHC", 3, "PP 3-6w (VTE Risk)")
        set_score("DMPA", 3, "PP 3-6w (VTE Risk)")
    elif pp == "3 weeks to <6 weeks (No VTE risks)":
        set_score("CHC", 2, "PP 3-6w (No Risk)")

    if inputs['breastfeeding'] == "0 to <6 weeks":
        set_score("CHC", 4, "Breastfeeding <6w")
        set_score("DMPA", 2, "Breastfeeding <6w")
    elif inputs['breastfeeding'] == "6 weeks to <6 months":
        set_score("CHC", 2, "Breastfeeding 6w-6m")

    # Postpartum IUD Logic
    if inputs['postpartum_iud_specific'] == "48 hours to 4 weeks":
        set_score("Cu-IUD", 3, "PP 48h-4w")
        set_score("LNG-IUS", 3, "PP 48h-4w")

    if inputs['postpartum_sepsis']:
        set_score("Cu-IUD", 4, "Postpartum Sepsis")
        set_score("LNG-IUS", 4, "Postpartum Sepsis")

    if inputs['post_abortion'] == "Second Trimester" and is_init:
        set_score("Cu-IUD", 2, "Abortion 2nd Tri")
        set_score("LNG-IUS", 2, "Abortion 2nd Tri")
    elif inputs['post_abortion'] == "Post-abortion Sepsis":
        set_score("Cu-IUD", 4, "Sepsis")
        set_score("LNG-IUS", 4, "Sepsis")

    # --- 3. CVD ---
    if "Multiple Risk Factors for CVD" in inputs['cvd_conditions']:
        set_score("CHC", 3, "Multiple CVD Risks")
        set_score("DMPA", 3, "Multiple CVD Risks")
        set_score("POP", 2, "Multiple CVD Risks")
        set_score("IMP", 2, "Multiple CVD Risks")
        set_score("LNG-IUS", 2, "Multiple CVD Risks")
        notes.append("⚠️ **CVD Warning:** Where more than one risk factor is present, clinical judgement must be applied.")

    if inputs['hypertension'] == "History (Controlled)":
        set_score("CHC", 3, "HTN History")
        set_score("DMPA", 2, "HTN History")
    elif inputs['hypertension'] == "140–159 / 90–99 (Stage 1)":
        set_score("CHC", 3, "HTN Stage 1")
        set_score("DMPA", 2, "HTN Stage 1")
    elif inputs['hypertension'] == "≥160 / ≥100 (Stage 2/3)":
        set_score("CHC", 4, "HTN Stage 2/3")
        set_score("DMPA", 2, "HTN Stage 2/3")
    elif inputs['hypertension'] == "Vascular Disease":
        set_score("CHC", 4, "HTN Vascular")
        set_score("DMPA", 3, "HTN Vascular")
        for m in ["POP", "IMP", "LNG-IUS"]: set_score(m, 2, "HTN Vascular")

    if "Hx High BP in Pregnancy" in inputs['cvd_conditions']:
        set_score("CHC", 2, "Hx BP Pregnancy")

    if "Ischaemic Heart Disease" in inputs['cvd_conditions']:
        set_score("CHC", 4, "IHD")
        set_score("DMPA", 3, "IHD")
        s = 2 if is_init else 3
        for m in ["POP", "IMP", "LNG-IUS"]: set_score(m, s, "IHD")

    if "Stroke / TIA" in inputs['cvd_conditions']:
        set_score("CHC", 4, "Stroke")
        set_score("DMPA", 3, "Stroke")
        set_score("LNG-IUS", 2, "Stroke")
        s = 2 if is_init else 3
        for m in ["POP", "IMP"]: set_score(m, s, "Stroke")

    if "Known Dyslipidaemias" in inputs['cvd_conditions']:
        for m in ["CHC", "POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Dyslipidaemias")

    if "Valvular & Congenital: Uncomplicated" in inputs['cvd_conditions']:
        set_score("CHC", 2, "Valvular Uncomp")
    if "Valvular & Congenital: Complicated" in inputs['cvd_conditions']:
        set_score("CHC", 4, "Valvular Comp")
        set_score("Cu-IUD", 2, "Valvular Comp")
        set_score("LNG-IUS", 2, "Valvular Comp")

    if "Cardiomyopathy: Normal" in inputs['cvd_conditions']:
        set_score("CHC", 2, "Cardiomyopathy Normal")
    if "Cardiomyopathy: Impaired" in inputs['cvd_conditions']:
        set_score("CHC", 4, "Cardiomyopathy Impaired")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS", "Cu-IUD"]: set_score(m, 2, "Cardiomyopathy Impaired")

    if "Atrial Fibrillation" in inputs['cvd_conditions']:
        set_score("CHC", 4, "Atrial Fib")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Atrial Fib")

    if "Long QT Syndrome" in inputs['cvd_conditions']:
        set_score("CHC", 2, "Long QT")
        set_score("DMPA", 2, "Long QT")
        if is_init:
            set_score("Cu-IUD", 3, "Long QT (Init)")
            set_score("LNG-IUS", 3, "Long QT (Init)")

    # --- 4. VTE ---
    if "Multiple Risk Factors for VTE eg Cancer, High BMI, thrombotic or inflammatory disorders" in inputs['vte_conditions']:
        set_score("CHC", 4, "Multiple VTE Risks")
        set_score("DMPA", 3, "Multiple VTE Risks")

    if "Hx VTE / Current VTE" in inputs['vte_conditions']:
        set_score("CHC", 4, "VTE Hx")
        set_score("DMPA", 3, "VTE Hx")
        for m in ["POP", "IMP", "LNG-IUS"]: set_score(m, 2, "VTE Hx")
    if "Family Hx VTE (1st Degree)" in inputs['vte_conditions']:
        set_score("CHC", 3, "Family VTE")
        set_score("DMPA", 2, "Family VTE")
    if "Major Surgery" in inputs['vte_conditions']:
        set_score("CHC", 4, "Major Surgery")
        set_score("DMPA", 3 if is_init else 2, "Major Surgery")
        set_score("IMP", 2, "Major Surgery")
        set_score("POP", 2, "Major Surgery")
    if "Immobility" in inputs['vte_conditions']:
        set_score("CHC", 3, "Immobility")
        set_score("DMPA", 2, "Immobility")

    if "Known thrombogenic mutations eg factor V Leiden, prothrombin mutation, Protein S, Protein C and antithrombin deficiencies" in inputs['vte_conditions']:
        set_score("CHC", 4, "Thrombogenic Mutation")
        set_score("DMPA", 3, "Thrombogenic Mutation")
        for m in ["POP", "IMP", "LNG-IUS"]: set_score(m, 2, "Thrombogenic Mutation")

    if "Superficial Venous Thrombosis" in inputs['vte_conditions']:
        set_score("CHC", 2, "Superficial VTE")
        set_score("DMPA", 2, "Superficial VTE")

    # --- 5. NEURO & THYROID ---
    if inputs['headache'] == "Non-migrainous (mild or severe)":
        if not is_init: set_score("CHC", 2, "Non-migrainous (Cont)")
    elif inputs['headache'] == "Migraine w/o aura":
        set_score("CHC", 2 if is_init else 3, "Migraine w/o Aura")
        if not is_init: set_score("POP", 2, "Migraine w/o Aura")  # I1 / C2
        for m in ["DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Migraine w/o Aura")
    elif inputs['headache'] == "Migraine w/ aura":
        set_score("CHC", 4, "Migraine Aura")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Migraine Aura")
    elif inputs['headache'] == "History aura >5y":
        set_score("CHC", 3, "History Aura")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "History Aura")

    if "IIH" in inputs['neuro_conditions']:
        set_score("CHC", 2, "IIH")

    # Note: Epilepsy and Mood Disorders are informational only (no score changes).

    if "MS (Immobility)" in inputs['neuro_conditions']:
        set_score("CHC", 3, "MS Immobility")
        set_score("DMPA", 2, "MS Immobility")
    if "MS (No immobility)" in inputs['neuro_conditions']:
        set_score("DMPA", 2, "MS No Immobility")

    # Thyroid Disorders (UKMEC 1 for all - included for completeness)
    if inputs['thyroid'] != "None":
        pass # All Score 1, so no override needed.

    # Thyroid Disorders (UKMEC 1 for all - included for completeness)
    if inputs['thyroid'] != "None":
        pass # All Score 1, so no override needed.

    # --- 6. GYNAE ---
    if inputs['bleeding'] == "Heavy or prolonged bleeding":
        set_score("Cu-IUD", 2, "Heavy Bleeding")
        set_score("LNG-IUS", 1 if is_init else 2, "Heavy Bleeding")
        for m in ["POP", "IMP", "DMPA"]: set_score(m, 2, "Heavy Bleeding")

    if inputs['bleeding'] == "Unexplained vaginal bleeding":
        s = 4 if is_init else 2
        set_score("Cu-IUD", s, "Unexplained Bleeding")
        set_score("LNG-IUS", s, "Unexplained Bleeding")
        set_score("DMPA", 3, "Unexplained Bleeding")
        set_score("IMP", 3, "Unexplained Bleeding")
        set_score("POP", 2, "Unexplained Bleeding")
        set_score("CHC", 2, "Unexplained Bleeding")

    if inputs['bleeding'] == "Irregular bleeding (no heavy)":
        for m in ["POP", "IMP", "DMPA"]: set_score(m, 2, "Irregular Bleeding")

    if "Endometriosis" in inputs['gynae_conditions']:
        set_score("Cu-IUD", 2, "Endometriosis")
    if "Severe Dysmenorrhoea" in inputs['gynae_conditions']:
        set_score("Cu-IUD", 2, "Dysmenorrhoea")
    if "CIN" in inputs['gynae_conditions']:
        set_score("LNG-IUS", 2, "CIN")
        set_score("DMPA", 2, "CIN")
        set_score("CHC", 2, "CIN")
    if "Cervical Ca (Awaiting Tx)" in inputs['gynae_conditions']:
        s = 4 if is_init else 2
        set_score("Cu-IUD", s, "Cervical Ca")
        set_score("LNG-IUS", s, "Cervical Ca")
        set_score("IMP", 2, "Cervical Ca")
        set_score("DMPA", 2, "Cervical Ca")
        set_score("CHC", 2, "Cervical Ca")
    if "Radical Trachelectomy" in inputs['gynae_conditions']:
        set_score("Cu-IUD", 3, "Trachelectomy")
        set_score("LNG-IUS", 3, "Trachelectomy")
        set_score("IMP", 2, "Trachelectomy")
        set_score("DMPA", 2, "Trachelectomy")
        set_score("CHC", 2, "Trachelectomy")

    if inputs['breast_mass'] == "Undiagnosed Breast Mass":
        set_score("CHC", 3 if is_init else 2, "Breast Mass")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Breast Mass")
    elif inputs['breast_mass'] == "Breast Ca: Current":
        for m in ["CHC", "POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 4, "Breast Ca Current")
    elif inputs['breast_mass'] == "Breast Ca: Completed Tx":
        for m in ["CHC", "POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 3, "Breast Ca Past")
    elif inputs['breast_mass'] == "Carriers of high risk gene mutations":
        set_score("CHC", 3, "Gene Carrier")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Gene Carrier")

    if "Fibroids: Distortion" in inputs['gynae_conditions']:
        set_score("Cu-IUD", 3, "Fibroids Distort")
        set_score("LNG-IUS", 3, "Fibroids Distort")
    if "Anatomical: Distorted cavity" in inputs['gynae_conditions']:
        set_score("Cu-IUD", 3, "Distorted Cavity")
        set_score("LNG-IUS", 3, "Distorted Cavity")
    if "Anatomical: Other abnormalities" in inputs['gynae_conditions']:
        set_score("Cu-IUD", 2, "Anatomical Abnorm")
        set_score("LNG-IUS", 2, "Anatomical Abnorm")

    if "PID: Past" in inputs['gynae_conditions']:
        pass  # DMPA stays at default 1
    if "PID: Current" in inputs['gynae_conditions']:
        s = 4 if is_init else 2
        set_score("Cu-IUD", s, "PID Current")
        set_score("LNG-IUS", s, "PID Current")
        # CHC and DMPA stay at default 1

    if "Ovarian Cancer" in inputs['cancer_other']:
        set_score("CHC", 2, "Ovarian Ca")
        set_score("DMPA", 2, "Ovarian Ca")

    if "Endometrial Cancer" in inputs['cancer_other']:
        s = 4 if is_init else 2
        set_score("Cu-IUD", s, "Endometrial Ca")
        set_score("LNG-IUS", s, "Endometrial Ca")
        set_score("CHC", 2, "Endometrial Ca")
        set_score("DMPA", 2, "Endometrial Ca")

    if inputs['gtd'] == "GTD: Decreasing hCG":
        set_score("Cu-IUD", 3, "GTD Decreasing")
        set_score("LNG-IUS", 3, "GTD Decreasing")
    elif inputs['gtd'] == "GTD: Persistently Elevated":
        set_score("Cu-IUD", 4, "GTD High")
        set_score("LNG-IUS", 4, "GTD High")

    # --- 7. INFECTIONS ---
    if inputs['sti'] == "Chlamydia, gonorrhoea or M.gen (Clinical Signs)":
        s = 4 if is_init else 2
        set_score("Cu-IUD", s, "STI Symptomatic")
        set_score("LNG-IUS", s, "STI Symptomatic")
    elif inputs['sti'] == "Chlamydia, gonorrhoea or M.gen (No Signs)":
        s = 3 if is_init else 2
        set_score("Cu-IUD", s, "STI Asymptomatic")
        set_score("LNG-IUS", s, "STI Asymptomatic")
    elif inputs['sti'] == "Other Current STI":
        set_score("Cu-IUD", 2, "Other STI")
        set_score("LNG-IUS", 2, "Other STI")
    elif inputs['sti'] == "Current Vaginitis (inc TV/BV)":
        set_score("Cu-IUD", 2, "Vaginitis")
        set_score("LNG-IUS", 2, "Vaginitis")

    if inputs['hiv'] == "HIV: Living (Well/On Tx)":
        set_score("Cu-IUD", 2, "HIV Well")
        set_score("LNG-IUS", 2, "HIV Well")
    elif inputs['hiv'] == "HIV: Living (Unwell/No Tx)":
        s = 3 if is_init else 2
        set_score("Cu-IUD", s, "HIV Unwell")
        set_score("LNG-IUS", s, "HIV Unwell")

    if inputs['taking_arvs']:
        notes.append("⚠️ **HIV Meds Note:** Refer to FSRH Clinical Effectiveness Unit Guidance and Liverpool HIV Drug Interactions Checker.")

    if inputs['tb'] == "TB: Pelvic":
        s = 4 if is_init else 3
        set_score("Cu-IUD", s, "Pelvic TB")
        set_score("LNG-IUS", s, "Pelvic TB")

    # --- 8. GI ---
    if inputs['gallbladder'] == "Gallbladder symptomatic: Treated by cholecystectomy":
        set_score("CHC", 2, "Gallbladder Treated")
        set_score("DMPA", 2, "Gallbladder Treated")
        set_score("LNG-IUS", 2, "Gallbladder Treated")
        set_score("IMP", 2, "Gallbladder Treated")
        set_score("POP", 2, "Gallbladder Treated")
    elif inputs['gallbladder'] == "Gallbladder symptomatic: Medically treated":
        set_score("CHC", 3, "Gallbladder Medical")
        set_score("DMPA", 2, "Gallbladder Medical")
        set_score("LNG-IUS", 2, "Gallbladder Medical")
        set_score("IMP", 2, "Gallbladder Medical")
        set_score("POP", 2, "Gallbladder Medical")
    elif inputs['gallbladder'] == "Gallbladder symptomatic: Current":
        set_score("CHC", 3, "Gallbladder Current")
        set_score("DMPA", 2, "Gallbladder Current")
        set_score("LNG-IUS", 2, "Gallbladder Current")
        set_score("IMP", 2, "Gallbladder Current")
        set_score("POP", 2, "Gallbladder Current")
    elif inputs['gallbladder'] == "Gallbladder: Asymptomatic":
        set_score("CHC", 2, "Gallbladder Asymp")
        set_score("DMPA", 2, "Gallbladder Asymp")
        set_score("LNG-IUS", 2, "Gallbladder Asymp")
        set_score("IMP", 2, "Gallbladder Asymp")
        set_score("POP", 2, "Gallbladder Asymp")

    if "Cholestasis: Pregnancy" in inputs['liver_conditions']:
        set_score("CHC", 2, "Cholestasis Preg")
    if "Cholestasis: COC-related" in inputs['liver_conditions']:
        set_score("CHC", 3, "Cholestasis COC")
        set_score("LNG-IUS", 2, "Cholestasis COC")
        set_score("IMP", 2, "Cholestasis COC")
        set_score("DMPA", 2, "Cholestasis COC")
        set_score("POP", 2, "Cholestasis COC")

    if inputs['hepatitis'] == "Hepatitis: Acute/Flare":
        set_score("CHC", 3 if is_init else 2, "Hep Acute")
    if inputs['cirrhosis'] == "Cirrhosis: Severe":
        set_score("CHC", 4, "Cirrhosis Severe")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 3, "Cirrhosis Severe")
    if inputs['liver_tumour'] == "Liver: Benign Adenoma":
        set_score("CHC", 4, "Liver Adenoma")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 3, "Liver Adenoma")
    elif inputs['liver_tumour'] == "Liver: Malignant":
        set_score("CHC", 4, "Liver Malignant")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 3, "Liver Malignant")
    elif inputs['liver_tumour'] == "Liver: Benign Focal Nodular":
        set_score("CHC", 2, "Liver Focal")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Liver Focal")
    if inputs['ibd']:
        set_score("CHC", 2, "IBD")
        set_score("DMPA", 2, "IBD")
        set_score("POP", 2, "IBD")

    # --- 9. ANAEMIA ---
    if inputs['thalassaemia']:
        set_score("Cu-IUD", 2, "Thalassaemia")
    if inputs['sickle_cell'] == "Sickle Cell Disease":
        set_score("CHC", 2, "Sickle Cell")
        set_score("DMPA", 2, "Sickle Cell")
        set_score("Cu-IUD", 2, "Sickle Cell")
    elif inputs['sickle_cell'] == "Sickle Cell Trait":
        notes.append("ℹ️ **Sickle Cell Trait:** Insufficient evidence. Small VTE risk; alternatives to CHC prioritized.")
    if inputs['iron_def']:
        set_score("Cu-IUD", 2, "Iron Deficiency")

    # --- 10. RHEUMATIC ---
    if inputs['rheumatoid']:
        set_score("CHC", 2, "Rheumatoid")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "Rheumatoid")
    if inputs['sle'] == "SLE: no antiphospholipid antibodies":
        set_score("CHC", 2, "SLE No Abs")
        for m in ["POP", "DMPA", "IMP", "LNG-IUS"]: set_score(m, 2, "SLE No Abs")
    elif inputs['sle'] == "positive antiphospholipid antibodies":
        set_score("CHC", 4, "SLE + Abs")
        set_score("DMPA", 3, "SLE + Abs")
        set_score("LNG-IUS", 2, "SLE + Abs")
        set_score("IMP", 2, "SLE + Abs")
        set_score("POP", 2, "SLE + Abs")

    # --- 11. OTHER ---
    if inputs['diabetes'] == "Diabetes: Non vascular disease (Non-insulin dependent)":
        for m in ["LNG-IUS", "IMP", "DMPA", "POP", "CHC"]: set_score(m, 2, "Diabetes Non-Ins")
    elif inputs['diabetes'] == "Diabetes: Non vascular disease (Insulin dependent)":
        for m in ["LNG-IUS", "IMP", "DMPA", "POP", "CHC"]: set_score(m, 2, "Diabetes Ins")
    elif inputs['diabetes'] == "Diabetes: Nephropathy / Retinopathy / Neuropathy" or inputs['diabetes'] == "Diabetes: Other Vascular":
        set_score("CHC", 3, "Diabetes Vasc/Neph")
        for m in ["LNG-IUS", "IMP", "DMPA", "POP"]: set_score(m, 2, "Diabetes Vasc/Neph")

    if inputs['ckd'] != "None":
        set_score("CHC", 4, "CKD Severe")
        set_score("DMPA", 3, "CKD Severe")
        set_score("Cu-IUD", 2, "CKD Severe")
        set_score("LNG-IUS", 2, "CKD Severe")
        set_score("IMP", 2, "CKD Severe")
        set_score("POP", 2, "CKD Severe")
        notes.append("⚠️ **POP Note (CKD):** Score 2 applies to POPs *excluding* drospirenone.")

    if inputs['transplant'] == "Transplant: Uncomp":
        for m in ["Cu-IUD", "LNG-IUS", "IMP", "DMPA", "POP", "CHC"]: set_score(m, 2, "Transplant Uncomp")
    elif inputs['transplant'] == "Transplant: Comp":
        set_score("CHC", 3, "Transplant Comp")
        s = 3 if is_init else 2
        set_score("Cu-IUD", s, "Transplant Comp")
        set_score("LNG-IUS", s, "Transplant Comp")
        for m in ["IMP", "DMPA", "POP"]: set_score(m, 2, "Transplant Comp")

    return scores, notes

# ==========================================
# PART 2: EMERGENCY CONTRACEPTION ENGINE
# ==========================================
def calculate_ec_scores(inputs):
    # 1. Initialize Default Safe Scores
    scores: dict[str, Any] = {"Cu-IUD": 1, "UPA (ellaOne)": 1, "LNG (Levonelle)": 1}
    notes = []

    # Helper to safely update scores (handling "NA")
    def set_score(method, new_score, reason):
        current = scores.get(method, 1)
        if current == "NA": return
        if new_score > current:
            scores[method] = new_score
            if f"**{method}** set to **{new_score}**: {reason}" not in notes:
                notes.append(f"**{method}** set to **{new_score}**: {reason}")

    # --- 2. TIMING LOGIC ---
    upsi = inputs['ec_upsi_time']
    ovulation_valid = inputs['ec_ovulation_exception']

    if upsi == "0 to 72 hours":
        pass
    elif upsi == "72 to 120 hours":
        scores["LNG (Levonelle)"] = "NA"
        notes.append("⚠️ **Timing:** LNG is not licensed after 72h.")
    elif upsi == ">120 hours":
        if ovulation_valid:
            scores["UPA (ellaOne)"] = "NA"
            scores["LNG (Levonelle)"] = "NA"
            notes.append("⚠️ **Timing:** Oral EC ineffective (>120h). Cu-IUD valid (within 5d of ovulation).")
        else:
            return {"Cu-IUD": "NA", "UPA (ellaOne)": "NA", "LNG (Levonelle)": "NA"}, ["⛔ **Timing:** Too late for all methods (>120h)."]

    # --- 3. MEDICAL CONDITIONS ---
    if inputs['ec_pregnancy']:
        return {"Cu-IUD": "NA", "UPA (ellaOne)": "NA", "LNG (Levonelle)": "NA"}, ["⚠️ **Pregnancy:** No known harm if used accidentally."]

    if inputs['ec_postpartum'] == "Postpartum <3 weeks":
         return {"Cu-IUD": "NA", "UPA (ellaOne)": "NA", "LNG (Levonelle)": "NA"}, ["ℹ️ **Postpartum:** EC is not required <3 weeks (no ovulation)."]
    elif inputs['ec_postpartum'] == "Postpartum 3 to <4 weeks":
        set_score("Cu-IUD", 3, "PP 3-4w (Perforation risk)")

    if inputs['ec_vte']:
        set_score("UPA (ellaOne)", 2, "Current VTE (on anticoagulants)")
        set_score("LNG (Levonelle)", 2, "Current VTE (on anticoagulants)")

    if inputs['ec_gtd'] == "Decreasing hCG levels":
        set_score("Cu-IUD", 3, "GTD Decreasing")
    elif inputs['ec_gtd'] == "Persistently elevated hCG levels":
        set_score("Cu-IUD", 4, "GTD Elevated")

    if inputs['ec_breast_ca'] != "None":
        set_score("UPA (ellaOne)", 2, "Breast Cancer")
        set_score("LNG (Levonelle)", 2, "Breast Cancer")

    if inputs['ec_fibroids'] == "With distortion of cavity":
        set_score("Cu-IUD", 3, "Fibroids Distort")
    if inputs['ec_anatomical'] == "Distorted uterine cavity":
        set_score("Cu-IUD", 3, "Distorted Cavity")
    elif inputs['ec_anatomical'] == "Other abnormalities":
        set_score("Cu-IUD", 2, "Other Abnormalities")

    if inputs['ec_ckd'] != "None":
        for m in ["Cu-IUD", "UPA (ellaOne)", "LNG (Levonelle)"]: set_score(m, 2, "CKD")

    if inputs['ec_ibd']:
        set_score("UPA (ellaOne)", 2, "IBD")
        set_score("LNG (Levonelle)", 2, "IBD")
        notes.append("⚠️ **IBD:** Oral absorption may be reduced.")

    if inputs['ec_porphyria']:
        set_score("UPA (ellaOne)", 2, "Porphyria")
        set_score("LNG (Levonelle)", 2, "Porphyria")

    if inputs['ec_repeated']:
        scores["Cu-IUD"] = "NA"
        notes.append("ℹ️ **Repeated Use:** Cu-IUD valid only if <5 days since *first* UPSI.")

    return scores, notes

# ==========================================
# PART 3: THE UI
# ==========================================
st.set_page_config(page_title="UKMEC 2025 Tool", page_icon="🏥", layout="wide")
st.title("UKMEC 2025 Clinical Decision Support")

tab1, tab2 = st.tabs(["📝 Standard Contraception", "🚨 Emergency Contraception"])

# --- TAB 1: STANDARD ---
with tab1:
    col_header_1, col_header_2 = st.columns([2, 1])
    with col_header_2:
        is_initiation = st.checkbox("Is this a New Method Initiation?", value=True)

    inputs = {}
    inputs['is_initiation'] = is_initiation

    with st.expander("1. Personal Characteristics", expanded=True):
        # Updated Age Buckets to include the "18 to <20" logic
        inputs['age_group'] = st.selectbox("Age Group", ["Menarche to <18 years", "18 to <20 years", "20–40 years", ">40–45 years", ">45 years"])

        # Note for BMI
        st.info("📝 **Note:** Please fill in **either** 'Current BMI' **or** 'History of Bariatric Surgery' (if applicable), but not both.")

        inputs['current_bmi'] = st.selectbox("Current BMI", ["<30", "BMI ≥30–34.9", "BMI ≥35"])
        inputs['bariatric'] = st.selectbox("History of Bariatric Surgery", ["No", "Yes (BMI <30)", "Yes (BMI ≥30–34.9)", "Yes (BMI ≥35)"])

        inputs['smoking'] = st.selectbox("Smoking", ["Non-smoker", "Age <35 and smoker", "Age ≥35 (<15 cigs/day)", "Age ≥35 (≥15 cigs/day)", "Age ≥35 Stopped smoking <1 year", "Age ≥35 Stopped smoking ≥1 year"])

    with st.expander("2. Reproductive History", expanded=True):
        # Explanatory Note for Timing
        st.info("ℹ️ **Instructions:** Please select the patient's **current timing** relative to childbirth. \n* **Postpartum fields:** Select the time elapsed since delivery to check safety for different methods.\n* **Breastfeeding:** Select the time elapsed since birth if the patient is currently breastfeeding.")

        inputs['postpartum'] = st.selectbox("Postpartum Non-IUD contraception (Time since birth)", ["Not Postpartum", "0 to <3 weeks (With VTE risks)", "0 to <3 weeks (No VTE risks)", "3 weeks to <6 weeks (With VTE risks)", "3 weeks to <6 weeks (No VTE risks)", "≥6 weeks"])
        inputs['postpartum_iud_specific'] = st.selectbox("Postpartum IUD (Time since birth)", ["Not Postpartum/Standard", "0 to ≤48 hours", "48 hours to 4 weeks", "≥4 weeks"])
        inputs['postpartum_sepsis'] = st.checkbox("Postpartum Sepsis")
        inputs['breastfeeding'] = st.selectbox("Breastfeeding (Time since birth)", ["None", "0 to <6 weeks", "6 weeks to <6 months", "≥6 months"])
        inputs['post_abortion'] = st.selectbox("Post-Abortion", ["None", "First Trimester", "Second Trimester", "Post-abortion Sepsis"])

    with st.expander("3. Cardiovascular & VTE"):
        inputs['cvd_conditions'] = st.multiselect("CVD Risks", ["Multiple Risk Factors for CVD", "Hx High BP in Pregnancy", "Ischaemic Heart Disease", "Stroke / TIA", "Known Dyslipidaemias", "Valvular & Congenital: Uncomplicated", "Valvular & Congenital: Complicated", "Cardiomyopathy: Normal", "Cardiomyopathy: Impaired", "Atrial Fibrillation", "Long QT Syndrome"])
        inputs['hypertension'] = st.selectbox("Hypertension", ["Normotensive", "History (Controlled)", "140–159 / 90–99 (Stage 1)", "≥160 / ≥100 (Stage 2/3)", "Vascular Disease"])

        inputs['vte_conditions'] = st.multiselect("VTE Conditions", [
            "Multiple Risk Factors for VTE eg Cancer, High BMI, thrombotic or inflammatory disorders",
            "Hx VTE / Current VTE",
            "Family Hx VTE (1st Degree)",
            "Major Surgery",
            "Immobility",
            "Known thrombogenic mutations eg factor V Leiden, prothrombin mutation, Protein S, Protein C and antithrombin deficiencies",
            "Superficial Venous Thrombosis",
            "Varicose Veins"
        ])

    with st.expander("4. Medical Conditions"):
        c1, c2 = st.columns(2)
        with c1:
            inputs['headache'] = st.selectbox("Headaches", ["None", "Non-migrainous (mild or severe)", "Migraine w/o aura", "Migraine w/ aura", "History aura >5y"])

            # --- STATIC GUIDANCE NOTE ---
            st.info("""
            ℹ️ **UKMEC Guidance Note:** The UKMEC makes no recommendation on the eligibility for antiepileptic drugs or anxiety and mood disorders.
            * **Antiepileptics:** Certain anti-epileptic drugs have the potential to affect the bioavailability of steroid hormones. Refer to Stockley’s Interaction Checker.
            * **Mood:** There is no consistent evidence that hormonal contraceptives worsen or improve anxiety or mood (affective disorders) in those with pre-existing conditions. When starting hormonal contraception, clinicians should provide individualized counseling and advise patients to monitor their mood.
            """)

            # Removed "Taking Anti-epileptics" and "Anxiety and Mood Disorders"
            inputs['neuro_conditions'] = st.multiselect("Neuro Conditions", ["IIH", "Epilepsy", "MS (No immobility)", "MS (Immobility)"])

            # Thyroid Disorders (UKMEC 1 for all)
            inputs['thyroid'] = st.selectbox("Thyroid Disorders", ["None", "Simple Goitre/Nodule", "Hyperthyroidism", "Hypothyroidism"])

            inputs['diabetes'] = st.selectbox("Diabetes", ["None", "Diabetes: Hx Gestational", "Diabetes: Non vascular disease (Non-insulin dependent)", "Diabetes: Non vascular disease (Insulin dependent)", "Diabetes: Nephropathy / Retinopathy / Neuropathy", "Diabetes: Other Vascular"])
        with c2:
            inputs['gallbladder'] = st.selectbox("Gallbladder", ["None", "Gallbladder symptomatic: Treated by cholecystectomy", "Gallbladder symptomatic: Medically treated", "Gallbladder symptomatic: Current", "Gallbladder: Asymptomatic"])
            inputs['liver_conditions'] = st.multiselect("Liver Conditions", ["Cholestasis: Pregnancy", "Cholestasis: COC-related"])
            inputs['hepatitis'] = st.selectbox("Hepatitis", ["None", "Hepatitis: Acute/Flare", "Hepatitis: Carrier/Chronic"])
            inputs['cirrhosis'] = st.selectbox("Cirrhosis", ["None", "Cirrhosis: Mild", "Cirrhosis: Severe"])
            inputs['liver_tumour'] = st.selectbox("Liver Tumours", ["None", "Liver: Benign Focal Nodular", "Liver: Benign Adenoma", "Liver: Malignant"])
            inputs['ibd'] = st.checkbox("IBD")

    with st.expander("5. Gynae & Infections"):
        inputs['bleeding'] = st.selectbox("Vaginal Bleeding", ["Normal", "Irregular bleeding (no heavy)", "Heavy or prolonged bleeding", "Unexplained vaginal bleeding"])
        inputs['gynae_conditions'] = st.multiselect("Gynae Conditions", ["Endometriosis", "Severe Dysmenorrhoea", "Cervical Ectropion", "CIN", "Cervical Ca (Awaiting Tx)", "Radical Trachelectomy", "Fibroids: No distortion", "Fibroids: Distortion", "Anatomical: Distorted cavity", "Anatomical: Other abnormalities", "PID: Past", "PID: Current"])
        inputs['breast_mass'] = st.selectbox("Breast Mass/Cancer", ["None", "Undiagnosed Breast Mass", "Breast: Benign", "Breast: Family Hx", "Carriers of high risk gene mutations", "Breast Ca: Current", "Breast Ca: Completed Tx"])
        inputs['cancer_other'] = st.multiselect("Other Cancers", ["Ovarian Cancer", "Endometrial Cancer"])
        inputs['gtd'] = st.selectbox("GTD", ["None", "GTD: Undetectable hCG", "GTD: Decreasing hCG", "GTD: Persistently Elevated"])
        inputs['sti'] = st.selectbox("STI Status", ["None", "Chlamydia, gonorrhoea or M.gen (Clinical Signs)", "Chlamydia, gonorrhoea or M.gen (No Signs)", "Other Current STI", "Current Vaginitis (inc TV/BV)"])
        inputs['hiv'] = st.selectbox("HIV Status", ["None", "HIV: High Risk", "HIV: Living (Well/On Tx)", "HIV: Living (Unwell/No Tx)"])
        inputs['taking_arvs'] = st.checkbox("Taking HIV Medications")
        inputs['tb'] = st.selectbox("Tuberculosis", ["None", "TB: Non-pelvic", "TB: Pelvic"])

    with st.expander("6. Other"):
        inputs['thalassaemia'] = st.checkbox("Thalassaemia")
        inputs['sickle_cell'] = st.selectbox("Sickle Cell", ["None", "Sickle Cell Disease", "Sickle Cell Trait"])
        inputs['iron_def'] = st.checkbox("Iron Deficiency")
        inputs['rheumatoid'] = st.checkbox("Rheumatoid Arthritis")
        inputs['sle'] = st.selectbox("SLE", ["None", "SLE: no antiphospholipid antibodies", "positive antiphospholipid antibodies"])
        inputs['ckd'] = st.selectbox("CKD", ["None", "CKD: Nephrotic", "CKD: Haemodialysis", "CKD: Peritoneal"])
        inputs['transplant'] = st.selectbox("Transplant", ["None", "Transplant: Uncomp", "Transplant: Comp"])

    final_scores, notes = calculate_scores(inputs)

    def get_color(score):
        if score == 1: return "green"
        if score == 2: return "orange"
        if score == 3: return "red"
        if score == 4: return "red"
        return "grey"

    st.divider()
    st.subheader("Results: Standard Contraception")
    col1, col2 = st.columns(2)
    methods = list(final_scores.items())
    half = len(methods) // 2
    with col1:
        for i in range(half):
            method, score = methods[i]
            color = get_color(score)
            st.markdown(f"### :{color}[{method}]")
            st.markdown(f"**Score: {score}**")
    with col2:
        for i in range(half, len(methods)):
            method, score = methods[i]
            color = get_color(score)
            st.markdown(f"### :{color}[{method}]")
            st.markdown(f"**Score: {score}**")
    if notes:
        st.info("📋 **Notes:**\n" + "\n".join([f"- {n}" for n in notes]))


# --- TAB 2: EMERGENCY CONTRACEPTION ---
with tab2:
    st.caption("Based on UKMEC 2025 Emergency Contraception Table")
    ec_inputs = {}

    # 1. TIMING LOGIC
    st.markdown("#### ⏱️ Timing & Eligibility")
    ec_inputs['ec_upsi_time'] = st.selectbox(
        "Time since FIRST Unprotected Sexual Intercourse (UPSI) this cycle",
        ["0 to 72 hours", "72 to 120 hours", ">120 hours"]
    )
    ec_inputs['ec_ovulation_exception'] = st.checkbox("Within 5 days of expected ovulation?")

    st.divider()

    # 2. CLINICAL CONDITIONS
    st.markdown("#### 🏥 Clinical Conditions")
    ec_inputs['ec_pregnancy'] = st.checkbox("Is the patient Pregnant?")
    ec_inputs['ec_postpartum'] = st.selectbox("Postpartum Status", ["None/Standard", "Postpartum <3 weeks", "Postpartum 3 to <4 weeks", "Postpartum ≥4 weeks"])

    ec_inputs['ec_obesity'] = st.checkbox("Obesity (BMI >26 or Weight >70kg)")
    ec_inputs['ec_ectopic'] = st.checkbox("Past Ectopic Pregnancy")
    ec_inputs['ec_vte'] = st.checkbox("Current VTE (on anticoagulants)")
    ec_inputs['ec_gtd'] = st.selectbox("Gestational Trophoblastic Disease", ["None", "Undetectable hCG levels", "Decreasing hCG levels", "Persistently elevated hCG levels"])
    ec_inputs['ec_breast_ca'] = st.selectbox("Breast Cancer", ["None", "Current breast cancer", "Past breast cancer"])
    ec_inputs['ec_fibroids'] = st.selectbox("Uterine Fibroids", ["None", "Without distortion of cavity", "With distortion of cavity"])
    ec_inputs['ec_anatomical'] = st.selectbox("Anatomical Abnormalities", ["None", "Distorted uterine cavity", "Other abnormalities"])
    ec_inputs['ec_ckd'] = st.selectbox("Chronic Kidney Disease", ["None", "Current nephrotic syndrome", "Haemodialysis", "Peritoneal dialysis"])
    ec_inputs['ec_ibd'] = st.checkbox("Inflammatory Bowel Disease")
    ec_inputs['ec_porphyria'] = st.checkbox("Acute Intermittent Porphyria")
    ec_inputs['ec_repeated'] = st.checkbox("Repeated use of UPA or LNG in same cycle")

    ec_scores, ec_notes = calculate_ec_scores(ec_inputs)

    st.divider()
    st.subheader("Results: Emergency Contraception")

    ec_col1, ec_col2, ec_col3 = st.columns(3)

    # Cu-IUD
    s = ec_scores["Cu-IUD"]
    c = get_color(s) if isinstance(s, int) else "grey"
    with ec_col1:
        st.markdown(f"### :{c}[Cu-IUD]")
        st.markdown(f"**Score: {s}**")

    # UPA
    s = ec_scores["UPA (ellaOne)"]
    c = get_color(s) if isinstance(s, int) else "grey"
    with ec_col2:
        st.markdown(f"### :{c}[UPA (ellaOne)]")
        st.markdown(f"**Score: {s}**")

    # LNG
    s = ec_scores["LNG (Levonelle)"]
    c = get_color(s) if isinstance(s, int) else "grey"
    with ec_col3:
        st.markdown(f"### :{c}[LNG (Levonelle)]")
        st.markdown(f"**Score: {s}**")

    if ec_notes:
        st.info("📋 **EC Clinical Notes:**\n" + "\n".join([f"- {n}" for n in ec_notes]))