
import streamlit as st

st.set_page_config(page_title="Triagem de Elegibilidade – FINALITY-HF", page_icon="✅", layout="centered")

st.title("Triagem de Elegibilidade – FINALITY-HF")
st.caption("Versão 1.0 (29/10/2025) • Baseado no protocolo v4.00 – critérios de inclusão/exclusão")

st.markdown("""
**Instruções**  
Responda **Sim/Não** para cada critério. Ao final, o sistema indica **Elegível** ou **Não elegível** e lista os motivos.
""")

# ===========================
# Inclusão
# ===========================
st.header("Critérios de Inclusão")

incl_reasons_fail = []

consent = st.radio("1) Consentimento livre e esclarecido obtido por escrito?", ["Sim", "Não"], horizontal=True)
if consent == "Não":
    incl_reasons_fail.append("Sem TCLE por escrito.")

idade = st.number_input("2) Idade (anos)", min_value=0, max_value=120, step=1, value=60)
if idade < 18:
    incl_reasons_fail.append("Idade < 18 anos.")

st.subheader("3) ICFEr sintomática")
nyha = st.selectbox("Classe NYHA na triagem/randomização", ["I", "II", "III", "IV"], index=1)
if nyha == "I":
    incl_reasons_fail.append("NYHA classe I (exige II–IV).")

lvef = st.number_input("Fração de ejeção (%) – valor mais recente (até 12 meses)", min_value=5.0, max_value=80.0, step=0.5, value=30.0)
if lvef >= 40:
    incl_reasons_fail.append("FE ≥ 40% (exige < 40%).")

st.markdown("**Peptídeo natriurético para qualificação**")
af = st.radio("Fibrilação atrial atual?", ["Não", "Sim"], horizontal=True)
recent_hf_hosp = st.radio("Hospitalização por IC nos últimos 3 meses?", ["Não", "Sim"], horizontal=True)
arni_4w = st.radio("Uso de ARNI nas 4 semanas anteriores à coleta do peptídeo natriurético?", ["Não", "Sim"], horizontal=True)

if arni_4w == "Sim":
    np_type = "NT-proBNP"
    st.info("Com ARNI nas 4 semanas, **use apenas NT-proBNP** para qualificação.")
else:
    np_type = st.selectbox("Tipo do peptídeo utilizado", ["NT-proBNP", "BNP"])

np_value = st.number_input(f"Valor de {np_type} (pg/mL)", min_value=0.0, step=1.0, value=1200.0)

# Determine thresholds
def qualifies_np(np_type, af, recent_hf_hosp, value):
    # Table thresholds
    if af == "Sim":
        thr_nt = 1000
        thr_bnp = 250
    else:
        if recent_hf_hosp == "Sim":
            thr_nt = 500
            thr_bnp = 125
        else:
            thr_nt = 700
            thr_bnp = 175
    if np_type == "NT-proBNP":
        return value >= thr_nt, thr_nt
    else:
        return value >= thr_bnp, thr_bnp

np_ok, thr_needed = qualifies_np(np_type, af, recent_hf_hosp, np_value)
if not np_ok:
    incl_reasons_fail.append(f"{np_type} abaixo do limiar de qualificação (necessário ≥ {thr_needed} pg/mL).")

arm_status = st.radio("4) Sem ARMs (espironolactona, eplerenona, canrenoato) por **intolerância/contraindicação** ou inelegibilidade clínica?", ["Sim", "Não"], horizontal=True)
if arm_status == "Não":
    incl_reasons_fail.append("Critério de 'sem ARMs por intolerância/inelegibilidade' não atendido.")

fertile = st.radio("5) Participante fértil com teste de gravidez negativo e anticoncepção conforme normas locais?", ["Não se aplica (não fértil / sexo masculino)", "Sim", "Não"], horizontal=False, index=0)
if fertile == "Não":
    incl_reasons_fail.append("Contracepção/gravidez – requisito não atendido.")

# ===========================
# Exclusão
# ===========================
st.header("Critérios de Exclusão")

excl_reasons = []

ex1 = st.radio("1) Uso de **qualquer ARM** (espironolactona, eplerenona, finerenona, esaxerenona, etc.) **nos últimos 30 dias**?", ["Não", "Sim"], horizontal=True)
if ex1 == "Sim":
    excl_reasons.append("Uso de ARM nos últimos 30 dias.")

ex2 = st.radio("2) Histórico de **hipercalemia severa** (K ≥ 6,0 mmol/L e/ou hospitalização/PS) **no contexto de ARM**?", ["Não", "Sim"], horizontal=True)
if ex2 == "Sim":
    excl_reasons.append("Hipercalemia severa prévia com ARM.")

egfr = st.number_input("3) TFGe (mL/min/1,73m²) na triagem", min_value=1.0, max_value=200.0, step=0.1, value=45.0)
k_serum = st.number_input("Potássio sérico (mmol/L) na triagem", min_value=2.0, max_value=8.0, step=0.1, value=4.7)
if egfr < 25:
    excl_reasons.append("TFGe < 25 mL/min/1,73m².")
if k_serum > 5.0:
    excl_reasons.append("K+ > 5,0 mmol/L.")

ex4 = st.radio("4) IM agudo/revascularização/cirurgia valvar/implante TRC nos últimos 30 dias ou planejado?", ["Não", "Sim"], horizontal=True)
if ex4 == "Sim":
    excl_reasons.append("Evento/Procedimento cardíaco recente/planejado (30 dias).")

ex5 = st.radio("5) Transplante cardíaco prévio ou listado com alta probabilidade; uso/planejamento de suporte circulatório mecânico; ventilação mecânica; inotrópico ambulatorial planejado?", ["Não", "Sim"], horizontal=True)
if ex5 == "Sim":
    excl_reasons.append("Cenário avançado (Tx/SCM/inotrópico/VM).")

ex6 = st.radio("6) Valvulopatia primária grave **não corrigida** considerada causa primária da IC (exceto RM/TR secundárias sem plano de intervenção)?", ["Não", "Sim"], horizontal=True)
if ex6 == "Sim":
    excl_reasons.append("Valvulopatia primária grave não corrigida e causal.")

ex7 = st.radio("7) Bradicardia sintomática ou BAV 2º/3º grau **sem** marcapasso?", ["Não", "Sim"], horizontal=True)
if ex7 == "Sim":
    excl_reasons.append("Bradi/BAV avançado sem MP.")

ex8 = st.radio("8) Cardiomiopatia por causas específicas (miocardite aguda <90 dias, amiloidose, hemocromatose, Fabry, CMH obstrutiva, congênita complexa, constrição pericárdica, cardiomiopatia reversível)?", ["Não", "Sim"], horizontal=True)
if ex8 == "Sim":
    excl_reasons.append("Cardiomiopatia específica que exclui.")

ex9 = st.radio("9) Doença pulmonar grave com O2 domiciliar / esteroide oral crônico; hipertensão pulmonar primária?", ["Não", "Sim"], horizontal=True)
if ex9 == "Sim":
    excl_reasons.append("Causa alternativa primária dos sintomas (pulmonar/HP primária).")

ex10a = st.radio("10a) Uso de **inibidores potentes de CYP3A4** (itraconazol, ritonavir, etc.) que não possam ser suspensos?", ["Não", "Sim"], horizontal=True)
ex10b = st.radio("10b) Uso de **indutores moderados/potentes de CYP3A4** (efavirenz, carbamazepina, fenitoína, erva-de-São-João, etc.) que não possam ser suspensos?", ["Não", "Sim"], horizontal=True)
ex10c = st.radio("10c) Uso de **dupla RAS** (mais de um: iECA/ARB/ARNI) **ou** inibidor direto de renina?", ["Não", "Sim"], horizontal=True)
ex10d = st.radio("10d) Uso de **diurético poupador de potássio** que não possa ser interrompido antes da randomização e durante o tratamento?", ["Não", "Sim"], horizontal=True)

if ex10a == "Sim":
    excl_reasons.append("Inibidor potente de CYP3A4 não suspenso.")
if ex10b == "Sim":
    excl_reasons.append("Indutor moderado/potente de CYP3A4 não suspenso.")
if ex10c == "Sim":
    excl_reasons.append("Dupla RAS (iECA/ARB/ARNI) ou inibidor de renina.")
if ex10d == "Sim":
    excl_reasons.append("Diurético poupador de K+ não suspenso.")

ex11 = st.radio("11) Hipersensibilidade conhecida à finerenona (substância ativa ou excipientes)?", ["Não", "Sim"], horizontal=True)
if ex11 == "Sim":
    excl_reasons.append("Hipersensibilidade ao PI.")

st.divider()

# Cálculo final
includes_ok = (len(incl_reasons_fail) == 0)
excludes_ok = (len(excl_reasons) == 0)
eligible = includes_ok and excludes_ok

st.subheader("Resultado da Triagem")
if eligible:
    st.success("✅ ELEGÍVEL para o estudo FINALITY-HF.")
else:
    st.error("❌ NÃO ELEGÍVEL para o estudo FINALITY-HF.")

# Mostrar motivos
if not includes_ok:
    st.markdown("**Falhas de Inclusão:**")
    for r in incl_reasons_fail:
        st.markdown(f"- {r}")

if not excludes_ok:
    st.markdown("**Critérios de Exclusão presentes:**")
    for r in excl_reasons:
        st.markdown(f"- {r}")

# Resumo exportável
st.divider()
st.subheader("Resumo (copiar/colar no prontuário)")
resumo = []
resumo.append(f"Idade: {idade} anos; NYHA: {nyha}; FE: {lvef:.1f}%")
resumo.append(f"AF atual: {af}; Hosp. IC <3m: {recent_hf_hosp}; ARNI <4sem: {arni_4w}")
resumo.append(f"{np_type}: {np_value:.0f} pg/mL (limiar necessário: ≥ {thr_needed} pg/mL)")
resumo.append(f"TFGe: {egfr:.1f} mL/min/1,73m²; K+: {k_serum:.1f} mmol/L")
resumo.append(f"TCLE: {consent}; Sem ARMs por intoler./ineleg.: {arm_status}")
resumo_text = " | ".join(resumo)
st.code(resumo_text, language="markdown")

st.caption("Este utilitário é auxiliar à decisão. Critérios adicionais/locais podem se aplicar.")

