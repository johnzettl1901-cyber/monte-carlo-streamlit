import streamlit as st
import random
import csv
import statistics
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["figure.dpi"] = 160
plt.rcParams["savefig.dpi"] = 160

##############Anleitung################
# 1. Cmd terminal öffnen
# 2. Eingeben:  cd C:\Python314
# 3. Eingeben:  python -m streamlit run "Monte Carlo Test.py"
##########################################


def lade_firmen(dateiname="firmen.csv"):
    firmen = []
    with open(dateiname, mode="r", encoding="utf-8") as datei:
        reader = csv.DictReader(datei)
        for zeile in reader:
            firmen.append({
                "Firma": zeile["Firma"],
                "Typ": zeile["Typ"],
                "Rendite": float(zeile["Rendite"]),
                "Volatilitaet": float(zeile["Volatilitaet"])
            })
    return firmen



def simulation_durchfuehren(startpreis, mittel_rendite, volatilitaet, zeit, simulationen, extrem,
                            progress_bar=None, status_text=None, global_offset=0, gesamt_simulationen=1):
    endpreise = []
    gewinne = 0
    alle_verlaeufe = []
    alle_verlaeufe2 = []
    tage_extrem = 0
    sum_verlauf = [0] * (zeit + 1)

    for s in range(simulationen):
        preis = startpreis
        preise = [startpreis]

        if progress_bar is not None and status_text is not None:
            aktueller_fortschritt = global_offset + s + 1
            progress_bar.progress(min(aktueller_fortschritt / gesamt_simulationen, 1.0))
            status_text.text(f"Simulation läuft: {aktueller_fortschritt}/{gesamt_simulationen}")

        for _ in range(zeit):
            rendite = random.gauss(mittel_rendite, volatilitaet)

            if extrem:
                crash_p = volatilitaet * 0.1
                if random.random() < crash_p:
                    schock = random.uniform(-2.5 * volatilitaet, 1.5 * volatilitaet)
                    rendite += schock
                    tage_extrem += 1

            preis = preis * (1 + rendite)
            preise.append(preis)

        endpreise.append(preis)

        for t in range(zeit + 1):
            sum_verlauf[t] += preise[t]

        if s < 200:
            alle_verlaeufe.append(preise)

        if s < 5:
            alle_verlaeufe2.append(preise)

    durchschnitts_verlauf = [x / simulationen for x in sum_verlauf]
    zufalls_verlauf = random.choice(alle_verlaeufe2) if alle_verlaeufe2 else [startpreis]

    mittelwert = sum(endpreise) / len(endpreise)
    durch = (mittelwert / startpreis - 1) * 100
    std = statistics.stdev(endpreise) if len(endpreise) > 1 else 0
    median = statistics.median(endpreise)

    endpreise_sorted = sorted(endpreise)
    q5 = endpreise_sorted[int(0.05 * len(endpreise))]
    q95 = endpreise_sorted[int(0.95 * len(endpreise))]

    beste = sorted(endpreise, reverse=True)[:3]
    schlechteste = sorted(endpreise)[:3]

    for preis in endpreise:
        if preis > startpreis:
            gewinne += 1

    wahrscheinlichkeit = gewinne / len(endpreise)
    gesamt_tage = simulationen * zeit
    anteil_extrem = (tage_extrem / gesamt_tage * 100) if extrem and gesamt_tage > 0 else 0

    return {
        "endpreise": endpreise,
        "alle_verlaeufe": alle_verlaeufe,
        "alle_verlaeufe2": alle_verlaeufe2,
        "durchschnitts_verlauf": durchschnitts_verlauf,
        "zufalls_verlauf": zufalls_verlauf,
        "mittelwert": mittelwert,
        "durchschnittliche_rendite": durch,
        "std": std,
        "median": median,
        "q5": q5,
        "q95": q95,
        "beste": beste,
        "schlechteste": schlechteste,
        "wahrscheinlichkeit": wahrscheinlichkeit,
        "tage_extrem": tage_extrem,
        "gesamt_tage": gesamt_tage,
        "anteil_extrem": anteil_extrem
    }




def simulation_portfolio_durchfuehren(startpreis, portfolio_assets, portfolio_gewichte, zeit, simulationen, extrem,
                                      progress_bar=None, status_text=None, global_offset=0, gesamt_simulationen=1):
    endpreise = []
    gewinne = 0
    alle_verlaeufe = []
    alle_verlaeufe2 = []
    tage_extrem = 0
    sum_verlauf = [0] * (zeit + 1)

    for s in range(simulationen):
        # Startwerte je Asset nach Gewichtung aufteilen
        asset_startwerte = [startpreis * gewicht for gewicht in portfolio_gewichte]

        # Für jedes Asset eigener aktueller Preis
        asset_preise = asset_startwerte.copy()

        # Für jedes Asset eigener Verlauf
        asset_verlaeufe = [[wert] for wert in asset_startwerte]

        if progress_bar is not None and status_text is not None:
            aktueller_fortschritt = global_offset + s + 1
            progress_bar.progress(min(aktueller_fortschritt / gesamt_simulationen, 1.0))
            status_text.text(f"Simulation läuft: {aktueller_fortschritt}/{gesamt_simulationen}")

        portfolio_verlauf = [startpreis]

        for _ in range(zeit):
            portfolio_tageswert = 0

            for i, asset in enumerate(portfolio_assets):
                rendite_asset = random.gauss(asset["Rendite"], asset["Volatilitaet"])

                if extrem:
                    crash_p = asset["Volatilitaet"] * 0.1
                    if random.random() < crash_p:
                        schock = random.uniform(-2.5 * asset["Volatilitaet"], 1.5 * asset["Volatilitaet"])
                        rendite_asset += schock
                        tage_extrem += 1

                asset_preise[i] = asset_preise[i] * (1 + rendite_asset)
                asset_verlaeufe[i].append(asset_preise[i])
                portfolio_tageswert += asset_preise[i]

            portfolio_verlauf.append(portfolio_tageswert)

        endpreis_portfolio = portfolio_verlauf[-1]
        endpreise.append(endpreis_portfolio)

        for t in range(zeit + 1):
            sum_verlauf[t] += portfolio_verlauf[t]

        if s < 200:
            alle_verlaeufe.append(portfolio_verlauf)

        if s < 5:
            alle_verlaeufe2.append(portfolio_verlauf)

    durchschnitts_verlauf = [x / simulationen for x in sum_verlauf]
    zufalls_verlauf = random.choice(alle_verlaeufe2) if alle_verlaeufe2 else [startpreis]

    mittelwert = sum(endpreise) / len(endpreise)
    durch = (mittelwert / startpreis - 1) * 100
    std = statistics.stdev(endpreise) if len(endpreise) > 1 else 0
    median = statistics.median(endpreise)

    endpreise_sorted = sorted(endpreise)
    q5 = endpreise_sorted[int(0.05 * len(endpreise))]
    q95 = endpreise_sorted[int(0.95 * len(endpreise))]

    beste = sorted(endpreise, reverse=True)[:3]
    schlechteste = sorted(endpreise)[:3]

    for preis in endpreise:
        if preis > startpreis:
            gewinne += 1

    wahrscheinlichkeit = gewinne / len(endpreise)
    gesamt_tage = simulationen * zeit * len(portfolio_assets)
    anteil_extrem = (tage_extrem / gesamt_tage * 100) if extrem and gesamt_tage > 0 else 0

    return {
        "endpreise": endpreise,
        "alle_verlaeufe": alle_verlaeufe,
        "alle_verlaeufe2": alle_verlaeufe2,
        "durchschnitts_verlauf": durchschnitts_verlauf,
        "zufalls_verlauf": zufalls_verlauf,
        "mittelwert": mittelwert,
        "durchschnittliche_rendite": durch,
        "std": std,
        "median": median,
        "q5": q5,
        "q95": q95,
        "beste": beste,
        "schlechteste": schlechteste,
        "wahrscheinlichkeit": wahrscheinlichkeit,
        "tage_extrem": tage_extrem,
        "gesamt_tage": gesamt_tage,
        "anteil_extrem": anteil_extrem
    }



def risiko_ampel(startpreis, gewinn_wahrscheinlichkeit, standardabweichung, median, q5):
    verlust_puffer = (startpreis - q5) / startpreis
    std_quote = standardabweichung / startpreis

    if (
        gewinn_wahrscheinlichkeit >= 0.70
        and median >= startpreis
        and verlust_puffer <= 0.15
        and std_quote <= 0.18
    ):
        return "gruen", "Grün – eher sicher"

    elif (
        gewinn_wahrscheinlichkeit >= 0.50
        and median >= startpreis * 0.95
        and verlust_puffer <= 0.30
        and std_quote <= 0.35
    ):
        return "gelb", "Gelb – mittleres Risiko"

    else:
        return "rot", "Rot – riskant"



def portfolio_kennzahlen(portfolio_assets, portfolio_gewichte_prozent):
    daten = []
    gewicht_summe = sum(portfolio_gewichte_prozent)

    for asset, gewicht in zip(portfolio_assets, portfolio_gewichte_prozent):
        gewicht_norm = gewicht / 100 if gewicht_summe > 0 else 0
        rendite_beitrag = gewicht_norm * asset["Rendite"] * 100
        risiko_beitrag = gewicht_norm * asset["Volatilitaet"] * 100
        kritikalitaet = gewicht * asset["Volatilitaet"]

        daten.append({
            "Firma": asset["Firma"],
            "Typ": asset["Typ"],
            "Gewichtung %": gewicht,
            "Rendite": asset["Rendite"],
            "Volatilitaet": asset["Volatilitaet"],
            "Ertragsbeitrag %": rendite_beitrag,
            "Risikobeitrag": risiko_beitrag,
            "Kritikalitaet": kritikalitaet
        })

    return pd.DataFrame(daten)



def zeige_metric_mit_farbe(label, wert_text, rot=False):
    farbe = "red" if rot else "#262730"
    st.markdown(
        f"""
        <div>
            <div style="font-size: 0.9rem; color: #6c757d;">{label}</div>
            <div style="font-size: 1.8rem; font-weight: 600; color: {farbe};">{wert_text}</div>
        </div>
        """,
        unsafe_allow_html=True
    )



def zeige_basis_kennzahlen(ergebnis, startpreis):
    st.subheader("Kennzahlen")

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Avg Rendite", f"{ergebnis['durchschnittliche_rendite']:.2f}%")
    with col2:
        zeige_metric_mit_farbe("Gewinnwahrsch.", f"{ergebnis['wahrscheinlichkeit'] * 100:.1f}%", rot=ergebnis["wahrscheinlichkeit"] < 0.5)
    with col3:
        st.metric("Avg Endpreis", f"{ergebnis['mittelwert']:.2f}")
    with col4:
        zeige_metric_mit_farbe("Median Endpreis", f"{ergebnis['median']:.2f}", rot=ergebnis["median"] < startpreis)
    with col5:
        st.metric("Standardabw.", f"{ergebnis['std']:.2f}")

    farbe_ampel, text_ampel = risiko_ampel(
    startpreis,
    ergebnis["wahrscheinlichkeit"],
    ergebnis["std"],
    ergebnis["median"],
    ergebnis["q5"]
)
    if farbe_ampel == "gruen":
        st.success(f"Risiko: {text_ampel}")
    elif farbe_ampel == "gelb":
        st.warning(f"Risiko: {text_ampel}")
    else:
        st.error(f"Risiko: {text_ampel}")

    col6, col7, col8, col9 = st.columns(4)
    with col6:
        st.metric("5%-Quantil", f"{ergebnis['q5']:.2f}")
    with col7:
        st.metric("95%-Quantil", f"{ergebnis['q95']:.2f}")
    with col8:
        st.metric("Bestes Ergebnis", f"{max(ergebnis['endpreise']):.2f}")
    with col9:
        st.metric("Schlechtestes Ergebnis", f"{min(ergebnis['endpreise']):.2f}")



def zeige_standard_diagramme(ergebnis, startpreis, titelfirma):
    st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
    st.subheader("Simulation und Auswertung")

    fig1, ax1 = plt.subplots()
    for verlauf in ergebnis["alle_verlaeufe"]:
        ax1.plot(verlauf)
    ax1.set_xlabel("Tage")
    ax1.set_ylabel("Preis")
    ax1.set_title(f"Simulations-Kursverläufe (erste 200) von {titelfirma}")
    ax1.grid(True)
    ax1.axhline(startpreis, linestyle="--", color="red", linewidth=3, label="Startpreis")
    ax1.axhline(ergebnis["mittelwert"], linestyle="--", color="blue", linewidth=3, label="Avg. Endpreis")
    ax1.legend()
    st.pyplot(fig1)

    if ergebnis["alle_verlaeufe2"]:
        fig2, ax2 = plt.subplots()
        y_min = min(min(verlauf) for verlauf in ergebnis["alle_verlaeufe2"])
        y_max = max(max(verlauf) for verlauf in ergebnis["alle_verlaeufe2"])

        ax2.axhspan(y_min - 10, startpreis, color="red", alpha=0.1)
        ax2.axhspan(startpreis, y_max + 10, color="green", alpha=0.1)

        for verlauf in ergebnis["alle_verlaeufe2"]:
            ax2.plot(verlauf)

        ax2.set_xlabel("Tage")
        ax2.set_ylabel("Preis")
        ax2.set_title(f"Simulations-Kursverläufe (5 Beispiele) von {titelfirma}")
        ax2.grid(True)
        ax2.axhline(startpreis, linestyle="--", color="red", linewidth=3, label="Startpreis")
        ax2.legend()
        st.pyplot(fig2)

    fig3, ax3 = plt.subplots()
    ax3.hist(ergebnis["endpreise"], bins=50)
    ax3.set_xlabel("Endpreis")
    ax3.set_ylabel("Häufigkeit")
    ax3.set_title(f"Verteilung der Simulations-Endpreise von {titelfirma}")
    ax3.grid(True)
    ax3.axvline(startpreis, linestyle="--", color="red", linewidth=2, label="Startpreis")
    ax3.legend()
    st.pyplot(fig3)

    endpreise_sorted = sorted(ergebnis["endpreise"])
    x = np.linspace(0, 1, len(endpreise_sorted))
    q25 = endpreise_sorted[int(0.25 * len(endpreise_sorted))]
    q50 = endpreise_sorted[int(0.50 * len(endpreise_sorted))]
    q75 = endpreise_sorted[int(0.75 * len(endpreise_sorted))]

    fig4, ax4 = plt.subplots()
    ax4.plot(x, endpreise_sorted)
    ax4.axhline(q25, linestyle="--", label="25% Quantil")
    ax4.axhline(q50, linestyle="-", color="red", linewidth=2, label="Median")
    ax4.axhline(q75, linestyle="--", label="75% Quantil")
    ax4.set_xlabel("Quantile")
    ax4.set_ylabel("Endpreis")
    ax4.set_title(f"Risikoprofil der Simulations-Endpreise von {titelfirma}")
    ax4.legend()
    ax4.grid(True)
    st.pyplot(fig4)
    st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
    st.markdown("### 3 beste Ergebnisse")
    for val in ergebnis["beste"]:
        st.write(f"{val:.2f}")

    st.markdown("### 3 schlechteste Ergebnisse")
    for val in ergebnis["schlechteste"]:
        st.write(f"{val:.2f}")

    if ergebnis["gesamt_tage"] > 0:
        st.write(
            f"Extreme Schwankungen: {ergebnis['tage_extrem']} von {ergebnis['gesamt_tage']} simulierten Tagen "
            f"({ergebnis['anteil_extrem']:.2f}%)"
        )
    st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)


# ---------------- App ----------------

st.title("Monte-Carlo-Simulator")
st.write("Wähle zuerst ganz oben den Modus. Danach bekommst du zwei klar getrennte Bereiche.")

firmen = lade_firmen()

# ---------------- Sidebar: erste und oberste Auswahl ----------------
st.sidebar.title("Modus")
hauptmodus = st.sidebar.radio(
    "Bitte wählen",
    ["Einzel-Asset", "Portfolio"],
    label_visibility="collapsed"
)
st.sidebar.divider()

# Standardwerte initialisieren
startpreis = 100.0
zeit = 100
simulationen = 1000
extrem = True
diagramme_anzeigen = True
simulations_liste = []
portfolio_auswahl = []
portfolio_assets = []
portfolio_gewichte_prozent = []
portfolio_gewichte = []

# ---------------- Einzel-Modus ----------------
if hauptmodus == "Einzel-Asset":
    st.sidebar.header("Einzel-Asset-Einstellungen")
    einzelquelle = st.sidebar.radio("Datenquelle", ["Beispiele", "Eigene Werte"])

    extrem = st.sidebar.checkbox("Extremereignisse berücksichtigen", value=True, key="einzel_extrem")
    diagramme_anzeigen = st.sidebar.checkbox("Einzel-Asset-Diagramme anzeigen", value=True, key="einzel_dia")

    startpreis = st.sidebar.number_input("Startpreis", min_value=1.0, value=100.0, step=10.0, key="einzel_startpreis")
    zeit = st.sidebar.number_input("Zeitraum in Tagen", min_value=1, value=100, step=1, key="einzel_zeit")
    simulationen = st.sidebar.number_input("Anzahl Simulationen", min_value=1, value=1000, step=100, key="einzel_sim")

    if einzelquelle == "Beispiele":
        asset_namen = [f"{firma['Firma']} ({firma['Typ']})" for firma in firmen]
        asset_auswahl = st.sidebar.selectbox("Asset auswählen", asset_namen, key="einzel_asset")
        index = asset_namen.index(asset_auswahl)
        simulations_liste = [firmen[index]]
    else:
        mittel_rendite_custom = st.sidebar.number_input(
            "Tägliche Rendite",
            value=0.0010,
            step=0.0001,
            format="%.4f",
            key="einzel_rendite"
        )
        volatilitaet_custom = st.sidebar.number_input(
            "Tägliche Volatilität",
            value=0.0200,
            step=0.0010,
            format="%.4f",
            key="einzel_vola"
        )
        simulations_liste = [{
            "Firma": "Custom",
            "Typ": "no-type",
            "Rendite": mittel_rendite_custom,
            "Volatilitaet": volatilitaet_custom
        }]

# ---------------- Portfolio-Modus ----------------
else:
    st.sidebar.header("Portfolio-Einstellungen")

    extrem = st.sidebar.checkbox("Extremereignisse berücksichtigen", value=True, key="portfolio_extrem")
    diagramme_anzeigen = st.sidebar.checkbox("Portfolio-Diagramme anzeigen", value=True, key="portfolio_dia")

    startpreis = st.sidebar.number_input("Portfolio-Startwert", min_value=1.0, value=100.0, step=10.0, key="portfolio_startpreis")
    zeit = st.sidebar.number_input("Zeitraum in Tagen", min_value=1, value=100, step=1, key="portfolio_zeit")
    simulationen = st.sidebar.number_input("Anzahl Simulationen", min_value=1, value=1000, step=100, key="portfolio_sim")

    asset_optionen = [f"{firma['Firma']} ({firma['Typ']})" for firma in firmen]
    portfolio_auswahl = st.sidebar.multiselect(
        "Portfolio-Assets auswählen",
        options=asset_optionen,
        key="portfolio_assets"
    )
####
    if len(portfolio_auswahl) > 0:
        st.sidebar.markdown("### Gewichtung")

        anzahl_assets = len(portfolio_auswahl)
        basisgewicht = round(100 / anzahl_assets, 2)
        auswahl_key = tuple(portfolio_auswahl)

        if "letzte_portfolio_auswahl" not in st.session_state:
            st.session_state.letzte_portfolio_auswahl = ()

        if "portfolio_gewichte_dict" not in st.session_state:
            st.session_state.portfolio_gewichte_dict = {}

        # Nur wenn sich die Auswahl geändert hat: komplett neu gleich verteilen
        if auswahl_key != st.session_state.letzte_portfolio_auswahl:
            neue_gewichte = {}

            for i, eintrag in enumerate(portfolio_auswahl):
                if i < anzahl_assets - 1:
                    neue_gewichte[eintrag] = basisgewicht
                else:
                    neue_gewichte[eintrag] = round(100 - sum(neue_gewichte.values()), 2)

            st.session_state.portfolio_gewichte_dict = neue_gewichte

            # GANZ WICHTIG:
            # auch die Widget-Zustände direkt überschreiben
            for pos, eintrag in enumerate(portfolio_auswahl):
                idx = asset_optionen.index(eintrag)
                widget_key = f"portfolio_gewicht_{idx}_{pos}"
                st.session_state[widget_key] = float(neue_gewichte[eintrag])

            st.session_state.letzte_portfolio_auswahl = auswahl_key

        for pos, eintrag in enumerate(portfolio_auswahl):
            idx = asset_optionen.index(eintrag)
            portfolio_assets.append(firmen[idx])

            widget_key = f"portfolio_gewicht_{idx}_{pos}"

            gewicht = st.sidebar.number_input(
                f"{firmen[idx]['Firma']} (%)",
                min_value=0.0,
                max_value=100.0,
                step=1.0,
                key=widget_key
            )

            st.session_state.portfolio_gewichte_dict[eintrag] = gewicht
            portfolio_gewichte_prozent.append(gewicht)

        gewicht_summe = sum(portfolio_gewichte_prozent)
        noch_offen = 100.0 - gewicht_summe

        if noch_offen > 0:
            st.sidebar.warning(f"Noch zu vergeben: {noch_offen:.2f} %")
        elif noch_offen < 0:
            st.sidebar.error(f"Um {-noch_offen:.2f} % über 100 %")
        else:
            st.sidebar.success("Gewichtung passt genau: 100.00 %")

        if gewicht_summe > 0:
            portfolio_gewichte = [g / 100 for g in portfolio_gewichte_prozent]
########################

# ---------------- Start ----------------
if st.button("Simulation starten"):
    if hauptmodus == "Einzel-Asset" and len(simulations_liste) == 0:
        st.warning("Bitte ein Asset auswählen.")

    elif hauptmodus == "Portfolio" and len(portfolio_auswahl) == 0:
        st.warning("Bitte mindestens ein Asset auswählen.")

    elif hauptmodus == "Portfolio" and round(sum(portfolio_gewichte_prozent), 2) != 100.00:
        st.warning(f"Die Portfolio-Gewichtung muss genau 100 % ergeben. Aktuell: {sum(portfolio_gewichte_prozent):.2f} %")

    else:
        progress_bar = st.progress(0)
        status_text = st.empty()

        # -------- Einzel-Asset komplett eigener Modus --------
        if hauptmodus == "Einzel-Asset":
            asset = simulations_liste[0]
            ergebnis = simulation_durchfuehren(
                startpreis=startpreis,
                mittel_rendite=asset["Rendite"],
                volatilitaet=asset["Volatilitaet"],
                zeit=int(zeit),
                simulationen=int(simulationen),
                extrem=extrem,
                progress_bar=progress_bar,
                status_text=status_text,
                global_offset=0,
                gesamt_simulationen=int(simulationen)
            )

            progress_bar.progress(1.0)
            status_text.text("Simulation abgeschlossen")
            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
            st.subheader("Einzel-Asset-Modus")
            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
            
            st.markdown(f"### {asset['Firma']}")
            st.caption(f"Typ: {asset['Typ']}")

            zeige_basis_kennzahlen(ergebnis, startpreis)

            if diagramme_anzeigen:
                zeige_standard_diagramme(ergebnis, startpreis, asset["Firma"])

        # -------- Portfolio komplett eigener Modus --------
        else:
            ergebnis = simulation_portfolio_durchfuehren(
                startpreis=startpreis,
                portfolio_assets=portfolio_assets,
                portfolio_gewichte=portfolio_gewichte,
                zeit=int(zeit),
                simulationen=int(simulationen),
                extrem=extrem,
                progress_bar=progress_bar,
                status_text=status_text,
                global_offset=0,
                gesamt_simulationen=int(simulationen)
            )

            progress_bar.progress(1.0)
            status_text.text("Simulation abgeschlossen")
            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
            st.subheader("Portfolio-Modus")
            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
            st.markdown("### Portfolio-Gesamtergebnis")

            zeige_basis_kennzahlen(ergebnis, startpreis)
############
            # Einzelne Portfolio-Assets separat simulieren
            asset_simulationen = []

            for i, asset in enumerate(portfolio_assets):
                asset_startwert = startpreis * portfolio_gewichte[i]

                asset_ergebnis = simulation_durchfuehren(
                    startpreis=asset_startwert,
                    mittel_rendite=asset["Rendite"],
                    volatilitaet=asset["Volatilitaet"],
                    zeit=int(zeit),
                    simulationen=int(simulationen),
                    extrem=extrem
                )

                asset_simulationen.append({
                    "Firma": asset["Firma"],
                    "Typ": asset["Typ"],
                    "Gewichtung %": portfolio_gewichte_prozent[i],
                    "Startwert": asset_startwert,

                    # Originalwerte des Assets
                    "Rendite": asset["Rendite"],
                    "Volatilitaet": asset["Volatilitaet"],

                    # Simulierte Kennzahlen
                    "Sim_Avg_Rendite %": asset_ergebnis["durchschnittliche_rendite"],
                    "Sim_Gewinnwkt %": asset_ergebnis["wahrscheinlichkeit"] * 100,
                    "Sim_Median": asset_ergebnis["median"],
                    "Sim_Q5": asset_ergebnis["q5"],
                    "Sim_Std": asset_ergebnis["std"],
                    "Erwarteter_Endwert": asset_ergebnis["mittelwert"],

                    "Ertragsbeitrag %": (portfolio_gewichte_prozent[i] / 100) * asset_ergebnis["durchschnittliche_rendite"],
                    "Risikobeitrag": (portfolio_gewichte_prozent[i] / 100) * asset_ergebnis["std"],
                    "Kritikalitaet": portfolio_gewichte_prozent[i] * asset_ergebnis["std"]
                })

            portfolio_df = pd.DataFrame(asset_simulationen)
            analyse_df = portfolio_df.copy()

            analyse_df["Rendite_Risiko"] = analyse_df["Sim_Avg_Rendite %"] / analyse_df["Sim_Std"].replace(0, np.nan)
            analyse_df["Gewicht_norm"] = analyse_df["Gewichtung %"] / 100

            rendite_median = analyse_df["Sim_Avg_Rendite %"].median()
            std_median = analyse_df["Sim_Std"].median()
            rr_median = analyse_df["Rendite_Risiko"].median()
            gewinn_median = analyse_df["Sim_Gewinnwkt %"].median()

            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
            st.subheader("Portfolio-Bewertung")
            portfolio_df_sort_risiko = portfolio_df.sort_values(by="Kritikalitaet", ascending=False)
            portfolio_df_sort_ertrag = portfolio_df.sort_values(by="Ertragsbeitrag %", ascending=False)
            kritisches_asset = portfolio_df_sort_risiko.iloc[0]
            ertragsstaerkstes_asset = portfolio_df_sort_ertrag.iloc[0]
            max_gewicht = portfolio_df["Gewichtung %"].max()
            anzahl_assets = len(portfolio_df)

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.metric("Anzahl Assets", f"{anzahl_assets}")
            with c2:
                st.metric("Größte Gewichtung", f"{max_gewicht:.1f}%")
            with c3:
                st.metric("Kritischster Wert", kritisches_asset["Firma"])
            with c4:
                st.metric("Stärkster Ertragsbeitrag", ertragsstaerkstes_asset["Firma"])

            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)

            st.subheader("Portfolio-Verteilung")

            namen = portfolio_df["Firma"].tolist()
            gewichte = portfolio_df["Gewichtung %"].tolist()

            # Diagramm 1: Portfolio-Gewichtung
            fig_port1, ax_port1 = plt.subplots(figsize=(10, 5))
            ax_port1.bar(namen, gewichte)
            ax_port1.set_title("Portfolio-Gewichtung")
            ax_port1.set_xlabel("Assets")
            ax_port1.set_ylabel("Gewichtung in %")
            ax_port1.grid(True, axis="y")
            ax_port1.tick_params(axis="x", rotation=30)

            fig_port1, ax_port1 = plt.subplots(figsize=(10, 5))

            ax_port1.bar(namen, gewichte)

            ax_port1.set_title("Portfolio-Gewichtung", pad=20)  # Abstand nach oben
            ax_port1.set_xlabel("Assets")
            ax_port1.set_ylabel("Gewichtung in %")

            ax_port1.grid(True, axis="y")
            ax_port1.tick_params(axis="x", rotation=30)

            # WICHTIG: mehr Platz nach oben schaffen
            ax_port1.set_ylim(0, max(gewichte) * 1.25)

            for i, wert in enumerate(gewichte):
                ax_port1.text(i, wert + (max(gewichte) * 0.02), f"{wert:.1f}%", ha="center")

            plt.subplots_adjust(top=0.85)  # statt tight_layout
            st.pyplot(fig_port1)
            
                      

            # Diagramm 2: Volatilität zu Rendite, Punktgröße = Gewichtung
            analyse_df["Empfehlungs_Score"] = (
                analyse_df["Sim_Avg_Rendite %"] * 0.45
                + analyse_df["Sim_Gewinnwkt %"] * 0.30
                + analyse_df["Rendite_Risiko"].fillna(0) * 12
                - analyse_df["Sim_Std"] * 0.18
            )

            farben = []
            punktgroessen = []

            erweitern_kandidaten = analyse_df[
                (
                    # 2 von 3 Kriterien reichen
                    (
                        (analyse_df["Sim_Avg_Rendite %"] > rendite_median)
                        & (analyse_df["Rendite_Risiko"] > rr_median * 0.9)
                    )
                    |
                    (
                        (analyse_df["Sim_Avg_Rendite %"] > rendite_median)
                        & (analyse_df["Sim_Gewinnwkt %"] > gewinn_median)
                    )
                    |
                    (
                        (analyse_df["Rendite_Risiko"] > rr_median)
                        & (analyse_df["Sim_Gewinnwkt %"] > gewinn_median)
                    )
                )
                # Risiko nicht zu hoch
                & (analyse_df["Sim_Std"] <= analyse_df["Sim_Std"].quantile(0.85))
            ].sort_values("Empfehlungs_Score", ascending=False)

            # NUR 1 BESTER Kandidat
            top_erweitern_namen = []
            if len(erweitern_kandidaten) > 0:
                top_erweitern_namen = [erweitern_kandidaten.iloc[0]["Firma"]]

            for _, row in analyse_df.iterrows():
                hohe_std = row["Sim_Std"] > std_median
                sehr_hohe_std = row["Sim_Std"] > std_median * 1.15

                niedrige_rendite = row["Sim_Avg_Rendite %"] < rendite_median
                deutlich_niedrige_rendite = row["Sim_Avg_Rendite %"] < rendite_median * 0.90

                schlechtes_rr = row["Rendite_Risiko"] < rr_median
                deutlich_schlechtes_rr = row["Rendite_Risiko"] < rr_median * 0.90

                niedrige_gewinnwkt = row["Sim_Gewinnwkt %"] < gewinn_median
                sehr_niedrige_gewinnwkt = row["Sim_Gewinnwkt %"] < max(40, gewinn_median - 10)

                sehr_hohes_gewicht = row["Gewichtung %"] >= analyse_df["Gewichtung %"].quantile(0.65)

                hohe_rendite = row["Sim_Avg_Rendite %"] > rendite_median
                gutes_rr = row["Rendite_Risiko"] > rr_median
                hohe_gewinnwkt = row["Sim_Gewinnwkt %"] > gewinn_median

                if (
                    sehr_hohes_gewicht
                    and (
                        (sehr_hohe_std and deutlich_niedrige_rendite)
                        or (sehr_hohe_std and sehr_niedrige_gewinnwkt)
                        or (deutlich_schlechtes_rr and sehr_niedrige_gewinnwkt)
                        or (hohe_std and deutlich_niedrige_rendite and schlechtes_rr)
                    )
                ):
                    farben.append("red")

                elif row["Firma"] in top_erweitern_namen:
                    farben.append("green")

                elif (
                    (hohe_rendite and gutes_rr)
                    or (hohe_rendite and hohe_gewinnwkt)
                    or (gutes_rr and hohe_gewinnwkt)
                ):
                    farben.append("blue")

                else:
                    farben.append("tan")

                punktgroessen.append(row["Gewichtung %"] * 35)

            fig_port2, ax_port2 = plt.subplots(figsize=(10, 6))

            ax_port2.scatter(
                analyse_df["Sim_Std"],
                analyse_df["Sim_Avg_Rendite %"],
                s=punktgroessen,
                c=farben,
                alpha=0.75
            )

            for _, row in analyse_df.iterrows():
                ax_port2.annotate(
                    row["Firma"],
                    (row["Sim_Std"], row["Sim_Avg_Rendite %"]),
                    xytext=(6, 6),
                    textcoords="offset points"
                )

            ax_port2.set_title("Volatilität im Verhältnis zur Rendite")
            ax_port2.set_xlabel("Simulierte Standardabweichung")
            ax_port2.set_ylabel("Simulierte Rendite in %")
            ax_port2.grid(True)

            import matplotlib.patches as mpatches
            legend_rot = mpatches.Patch(color="red", label="Reduzieren")
            legend_tan = mpatches.Patch(color="tan", label="Beobachten")
            legend_blau = mpatches.Patch(color="blue", label="Halten / vertretbar")
            legend_gruen = mpatches.Patch(color="green", label="Erweitern")

            ax_port2.legend(
                handles=[legend_rot, legend_tan, legend_blau, legend_gruen],
                title="Empfehlung",
                loc="upper left"
            )

            plt.subplots_adjust(top=0.9)
            st.pyplot(fig_port2)

            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
            st.subheader("Empfehlungsbereich")

            reduzieren = []
            beobachten = []
            vertretbar = []
            erweitern = []

            for _, row in analyse_df.iterrows():
                hohe_std = row["Sim_Std"] > std_median
                sehr_hohe_std = row["Sim_Std"] > std_median * 1.15

                niedrige_rendite = row["Sim_Avg_Rendite %"] < rendite_median
                deutlich_niedrige_rendite = row["Sim_Avg_Rendite %"] < rendite_median * 0.90

                schlechtes_rr = row["Rendite_Risiko"] < rr_median
                deutlich_schlechtes_rr = row["Rendite_Risiko"] < rr_median * 0.90

                niedrige_gewinnwkt = row["Sim_Gewinnwkt %"] < gewinn_median
                sehr_niedrige_gewinnwkt = row["Sim_Gewinnwkt %"] < max(40, gewinn_median - 10)

                sehr_hohes_gewicht = row["Gewichtung %"] >= analyse_df["Gewichtung %"].quantile(0.65)

                hohe_rendite = row["Sim_Avg_Rendite %"] > rendite_median
                gutes_rr = row["Rendite_Risiko"] > rr_median
                hohe_gewinnwkt = row["Sim_Gewinnwkt %"] > gewinn_median

                if (
                    sehr_hohes_gewicht
                    and (
                        (sehr_hohe_std and deutlich_niedrige_rendite)
                        or (sehr_hohe_std and sehr_niedrige_gewinnwkt)
                        or (deutlich_schlechtes_rr and sehr_niedrige_gewinnwkt)
                        or (hohe_std and deutlich_niedrige_rendite and schlechtes_rr)
                    )
                ):
                    reduzieren.append(row)

                elif row["Firma"] in top_erweitern_namen:
                    erweitern.append(row)

                elif (
                    (hohe_rendite and gutes_rr)
                    or (hohe_rendite and hohe_gewinnwkt)
                    or (gutes_rr and hohe_gewinnwkt)
                ):
                    vertretbar.append(row)

                else:
                    beobachten.append(row)

            st.markdown("### Reduzieren")
            if len(reduzieren) == 0:
                st.error("Aktuell kein klarer Kandidat zum Reduzieren.")
            else:
                for row in reduzieren:
                    st.error(
                        f"**{row['Firma']}**: Reduzieren sinnvoll, da sehr hohe simulierte Schwankung "
                        f"({row['Sim_Std']:.2f}), schwaches Rendite-Risiko-Verhältnis "
                        f"({row['Rendite_Risiko']:.2f}), geringe Gewinnwahrscheinlichkeit "
                        f"({row['Sim_Gewinnwkt %']:.1f}%) und zugleich hohe Gewichtung "
                        f"({row['Gewichtung %']:.1f}%)."
                    )

            st.markdown("### Beobachten")
            if len(beobachten) == 0:
                st.warning("Aktuell keine neutralen Beobachtungskandidaten.")
            else:
                for row in beobachten[:5]:
                    st.warning(
                        f"**{row['Firma']}**: Beobachten, da die Kennzahlen aktuell gemischt sind. "
                        f"Gewichtung: {row['Gewichtung %']:.1f}%, simulierte Rendite: "
                        f"{row['Sim_Avg_Rendite %']:.2f}%, simulierte Standardabweichung: "
                        f"{row['Sim_Std']:.2f}, Gewinnwahrscheinlichkeit: {row['Sim_Gewinnwkt %']:.1f}%."
                    )

            st.markdown("### Halten / vertretbar")
            if len(vertretbar) == 0:
                st.info("Aktuell kein klarer Halten-Kandidat.")
            else:
                for row in vertretbar:
                    st.info(
                        f"**{row['Firma']}**: Aktuell vertretbar zu halten, da Rendite "
                        f"({row['Sim_Avg_Rendite %']:.2f}%), Gewinnwahrscheinlichkeit "
                        f"({row['Sim_Gewinnwkt %']:.1f}%) und Rendite-Risiko-Verhältnis "
                        f"({row['Rendite_Risiko']:.2f}) insgesamt solide sind."
                    )

            st.markdown("### Erweitern")
            if len(erweitern) == 0:
                st.success("Aktuell kein klarer Ausbaukandidat.")
            else:
                for row in erweitern:
                    st.success(
                        f"**{row['Firma']}**: Erweiterung sinnvoll, da überdurchschnittliche simulierte Rendite "
                        f"({row['Sim_Avg_Rendite %']:.2f}%), starke Gewinnwahrscheinlichkeit "
                        f"({row['Sim_Gewinnwkt %']:.1f}%) und gutes Rendite-Risiko-Verhältnis "
                        f"({row['Rendite_Risiko']:.2f}) bei gleichzeitig nicht überhöhtem Risiko vorliegen."
                    )
            



            st.markdown("<hr style='border: 2px solid #888; margin: 25px 0;'>", unsafe_allow_html=True)
            st.markdown("### Portfolio-Tabelle")

            anzeige_df = portfolio_df.copy()
            anzeige_df["Rendite"] = anzeige_df["Rendite"].map(lambda x: f"{x:.4f}")
            anzeige_df["Volatilitaet"] = anzeige_df["Volatilitaet"].map(lambda x: f"{x:.4f}")
            anzeige_df["Gewichtung %"] = anzeige_df["Gewichtung %"].map(lambda x: f"{x:.1f}")
            anzeige_df["Ertragsbeitrag %"] = anzeige_df["Ertragsbeitrag %"].map(lambda x: f"{x:.3f}")
            anzeige_df["Risikobeitrag"] = anzeige_df["Risikobeitrag"].map(lambda x: f"{x:.3f}")
            anzeige_df["Kritikalitaet"] = anzeige_df["Kritikalitaet"].map(lambda x: f"{x:.4f}")
            st.dataframe(anzeige_df, use_container_width=True, hide_index=True)

            if diagramme_anzeigen:
                zeige_standard_diagramme(ergebnis, startpreis, "Portfolio")
##