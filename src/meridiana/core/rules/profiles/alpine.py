"""Declared PV checks for Vienna, Bavaria and Swiss fire protection guidance."""

from meridiana.core.rules.profiles.national import Choice, Country, Limit, Note
from meridiana.core.rules.types import StandardRef
from meridiana.i18n import N_


_WBTV = "Wien WBTV 2023 §§ 1, 2, 5 (LGBl. 14/2024, 26/2026), Anlagen 5, 6"
_RL2 = "Wien OIB RL 2 (05/2023)"
_RL21 = "Wien OIB RL 2.1 (05/2023)"
_ROOFS = _RL2 + " § 3.13.1 p. 9 / " + _RL21 + " § 3.11.1 p. 7"
_FACADE = _RL2 + " § 3.5.14 p. 6"
_FACTORY = _RL21 + " § 3.9.7-9 p. 6"
_TOR = "E-Control TOR Typ A v1.4 (01.06.2026) § 2.1 p. 9, § 6.3 pp. 40-43"
_ROOF = (("at_case", "g34|g5|large"),)
_MULTI = {"one": N_("One PV array"), "many": N_("Several PV arrays")}
_EQUIVALENCE = {
    "measure": N_("Present, measure all sections without equivalent protection"),
    "equiv": N_("Equivalent measures against horizontal fire spread throughout"),
}


def _roof_gaps():
    # Both roof provisions use the same distances, but only where the object exists.
    for key, label, condition in (
        ("arrays", N_("Minimum gap between roof arrays"), ("at_arrays", "many")),
        ("openings", N_("Minimum module distance to skylight domes and smoke and heat vents"), ("at_openings", "yes")),
    ):
        for covering, distance in (("a2", 1), ("other", 2)):
            yield Limit(f"at_{key}_{covering}", label, "m", ">=", distance, _ROOFS,
                        (condition, ("at_cover", covering)))


_AUSTRIA = Country(
    "at", N_("Austria"), "Europe/Vienna",
    N_("Vienna building rules for declared roofs and façades. Confirm the applicable Land provisions, grid "
       "contract and incentives."),
    (
        Choice("at_law", N_("Land and applicable fire safety rules"), {
            "wien": N_("Vienna, WBTV 2023 from 23 February 2024, no pending case at entry into force"),
            "prior": N_("Vienna, earlier or already pending case"),
            "other": N_("Another Land or legal regime"),
        }, _WBTV),
        Choice("at_case", N_("Installation under the standard OIB provisions"), {
            "g34": N_("RL 2 roof, building class 3 or 4"),
            "g5": N_("RL 2 roof, building class 5"),
            "large": N_("RL 2.1 industrial building, roof area over 1,800 m²"),
            "small": N_("RL 2.1 industrial building, roof area up to 1,800 m²"),
            "wall": N_("RL 2 façade, building class 4 or 5"),
            "factory": N_("RL 2.1 industrial façade"),
            "other": N_("Other, mixed, special or alternative design"),
        }, _WBTV + ", RL 2 / 2.1 § 0 p. 2, §§ 3.5, 3.13 / 3.9, 3.11", (("at_law", "wien"),)),
        Choice("at_penetration", N_("Conditions for limiting fire penetration"), {
            "yes": N_("Roof over 1,600 m², use under §§ 7.5 to 7.7 or automatic suppression"),
            "no": N_("None of these conditions"),
        }, _RL2 + " § 3.13.2 p. 10", (("at_case", "g34"),)),
        Limit("at_extent", N_("Largest roof array dimension"), "m", "<=", 40, _ROOFS, _ROOF),
        Choice("at_wall", N_("Fire compartment wall"), {
            **_EQUIVALENCE, "none": N_("No fire compartment wall"),
        }, _ROOFS, _ROOF),
        Limit("at_axis", N_("Minimum module distance to the compartment wall centreline"),
              "m", ">=", 1, _ROOFS, (("at_wall", "measure"),)),
        Choice("at_boundary", N_("Neighbouring property or building plot boundary"),
               _EQUIVALENCE, _ROOFS, _ROOF),
        Limit("at_plot", N_("Minimum module distance to the property or plot boundary"),
              "m", ">=", 1, _ROOFS, (("at_boundary", "measure"),)),
        Choice("at_access", N_("Roof exit used by firefighters"), {
            "yes": N_("Roof exit used for access"),
            "no": N_("No such exit"),
        }, _ROOFS, _ROOF),
        Limit("at_landing", N_("Minimum PV clearance at the firefighter exit landing"),
              "m", ">=", 3, _ROOFS, (("at_access", "yes"),)),
        Choice("at_cover", N_("Roof covering classification"), {
            "a2": N_("Meets A2"), "other": N_("Does not meet A2"),
        }, _ROOFS, _ROOF),
        Choice("at_arrays", N_("Roof arrays"), _MULTI, _ROOFS, _ROOF),
        Choice("at_openings", N_("Skylight domes or smoke and heat vents"), {
            "yes": N_("At least one present"), "no": N_("None present"),
        }, _ROOFS, _ROOF),
        *_roof_gaps(),
        Limit("at_facade_extent", N_("Largest industrial façade array dimension"),
              "m", "<=", 40, _FACTORY, (("at_case", "factory"),)),
        Choice("at_facade_arrays", N_("Industrial façade arrays"), _MULTI, _FACTORY,
               (("at_case", "factory"),)),
        Limit("at_facade_gap", N_("Minimum gap between industrial façade arrays"),
              "m", ">=", 2, _FACTORY, (("at_facade_arrays", "many"),)),
        Choice("at_tor", N_("TOR v1.4 from 1 June 2026, new or substantially modified parallel generation"), {
            "current": N_("Distribution contract after entry into force, no prior connection concept or offer, "
                          "below 110 kV"),
            "other": N_("Other voltage, contract, exception or operating mode"),
        }, _TOR),
        Choice("at_capacity", N_("Maximum generating capacity Pmax"), {
            "mini": N_("Microgeneration, total up to 0.8 kW"),
            "a": N_("Over 0.8 kW and below 250 kW"),
            "higher": N_("250 kW or more"),
        }, _TOR, (("at_tor", "current"),)),
    ),
    (
        Note(N_("Check the Land rules and transitional provisions in the permit file. Vienna distances are inactive."),
             _WBTV, (("at_law", "prior|other"),), "warn"),
        Note(N_("Identify the applicable OIB chapter and record any equivalent protection or special conditions "
                "with the authority."),
             _WBTV, (("at_case", "other"),), "warn"),
        Note(N_("Check module evidence for BROOF(t1) or a glass or A2 top surface, including the A2 frame "
                "provision. Verify mineral A2 supports for array junction boxes and inverters."),
             _ROOFS, _ROOF, "warn"),
        Note(N_("Document firefighter access to the roof and any equivalent measures at walls or boundaries. "
                "Keep smoke and heat vents effective."),
             _ROOFS, _ROOF, "warn"),
        *(Note(N_("Document how the roof assembly limits fire penetration into the building under § 3.13.3."),
               _RL2 + " §§ 3.13.2-3 p. 10", (trigger,), "warn")
          for trigger in (("at_case", "g5"), ("at_penetration", "yes"))),
        Note(N_("Keep arrays clear of the § 3.10.2 measures where a main fire section has over 1,800 m² of roof. "
                "Preserve protection at penetrations."),
             _RL21 + " §§ 3.10.2, 3.11.1(e) pp. 6-7", (("at_case", "large"),), "warn"),
        Note(N_("Check any parallel RL 2 provisions. With automatic suppression, document protection against "
                "fire penetration regardless of roof area."),
             _RL21 + " §§ 0, 3.11.2-3 pp. 2, 7", (("at_case", "small|large"),), "warn"),
        Note(N_("Check Table 1a item 1.4 and rescue routes. Limit fire spread and large falling parts at the "
                "second storey above the fire. For PV cavities under §§ 3.5.7 or 3.5.8 verify barriers at every "
                "storey."),
             _FACADE, (("at_case", "wall"),), "warn"),
        Note(N_("Check module classification against the industrial wall design and areas reachable for external "
                "firefighting."),
             _FACTORY, (("at_case", "factory"),), "warn"),
        Note(N_("Check the full LV installation rules and agree with responders how to identify and isolate live "
                "DC sections. Confirm whether R 11-1 applies locally."),
             "OVE E 8101:2025-10-01 § 11 p. 2 / LVwG Tirol 29.07.2024, 2024/48/1356-10 (R 11-1)", level="warn"),
        Note(N_("Verify written notice at least two weeks before commissioning, decoupling protection, LFSM-O, "
                "harmonics, flicker, fixed unity power factor and correct import metering."),
             _TOR, (("at_capacity", "mini"),), "warn"),
        Note(N_("Obtain the operator’s type A decoupling scheme, protection settings and commissioning evidence."),
             _TOR, (("at_capacity", "a"),), "warn"),
        Note(N_("Confirm the higher generator category and its connection requirements with the operator."),
             _TOR, (("at_capacity", "higher"),), "warn"),
        Note(N_("Confirm the applicable TOR version and exceptions with the operator, including any remaining "
                "protection duties."),
             _TOR, (("at_tor", "other"),), "warn"),
        Note(N_("Verify supply and installation dates and any transitional VAT entitlement. Austria’s general PV "
                "zero rate ended on 31 March 2025."),
             "oesterreich.gv.at Photovoltaik 2026, UStG § 28(62-63)"),
        Note(N_("Use the contracted export price for the settlement month. Record any EAG grant separately using "
                "the call and award letter."),
             "OeMAG Marktpreis 2026, ÖSG §§ 13, 41 / EAG Investitionszuschüsse 08-22.10.2026"),
    ),
    (
        StandardRef("WBTV Wien", "2023, LGBl. 26/2026", "reference_only",
                    "https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=LrW&Gesetzesnummer=20000702"),
        StandardRef("Wien OIB RL 2", "2023-05", "as_implemented",
                    "https://www.ris.bka.gv.at/Dokumente/Landesnormen/LWI40016795/Anlage_5.pdf"),
        StandardRef("Wien OIB RL 2.1", "2023-05", "as_implemented",
                    "https://www.ris.bka.gv.at/Dokumente/Landesnormen/LWI40016796/Anlage_6.pdf"),
        StandardRef("TOR Typ A", "1.4", "reference_only",
                    "https://www.e-control.at/documents/1785851/1811582/TOR%2BStromerzeugungsanlagen%2BTyp%2BA%2BVersion%2B1.4%2B%287%29.pdf/093752f5-e220-0731-b8a8-bfa85ccb7287?t=1780897058735"),
        StandardRef("OVE E 8101", "2025-10-01", "reference_only",
                    "https://www.ove.at/fileadmin/userdaten/docs/standardization/OVE-E8101_2025_Anwendungsbereich.pdf"),
        StandardRef("LVwG Tirol 2024/48/1356-10", "2024-07-29", "reference_only",
                    "https://www.ris.bka.gv.at/JudikaturEntscheidung.wxe?Abfrage=Lvwg&Dokumentnummer=LVWGT_TI_20240729_LVwG_2024_48_1356_10_00"),
        StandardRef("OeMAG Marktpreis", "2026", "reference_only",
                    "https://www.oem-ag.at/marktpreis"),
        StandardRef("EAG", "2026", "reference_only",
                    "https://www.oesterreich.gv.at/de/themen/umwelt_und_klima/energie_und_ressourcen_sparen/1/Seite.2430320"),
    ),
)


_BAY = "BayBO (01.05.2026)"
_BAY_ROOF = _BAY + " Art. 30(5) S. 1, S. 2 Nr. 2 pp. 1-2 / GVBl. 2024 p. 605 §§ 12 Nr. 4, 19"
_BAY_WALL = _BAY + " Art. 26(1), (3)-(5) p. 1"
_NA = "VDE-AR-N 4105:2026-03, VDE FNN FAQ 28.05.2026 § 6.1 (NA-Schutz)"
_EEG = "BNetzA Einspeisevergütung 01.08-31.12.2026, EEG 2023 §§ 21, 48, 49, 53"


_GERMANY = Country(
    "de", N_("Germany"), "Europe/Berlin",
    N_("Bavarian roofs and façades. Separate checks for low-voltage grid protection and EEG feed-in documents."),
    (
        Choice("de_law", N_("Land and applicable building code"), {
            "by": N_("Bavaria, BayBO text applicable from 1 May 2026"),
            "other": N_("Another Land, edition or approved deviation"),
        }, _BAY + " Art. 26, 30"),
        Choice("de_site", N_("PV installation in Bavaria"), {
            "roof": N_("Roof, any module tilt"),
            "wall": N_("External wall"),
            "both": N_("Roof and external wall"),
            "other": N_("Other installation"),
        }, _BAY + " Art. 26, 30", (("de_law", "by"),)),
        Choice("de_wall", N_("Fire walls and permitted substitute walls"), {
            "exposed": N_("At least one wall does not protect the PV system against fire spread"),
            "protected": N_("All relevant walls provide documented protection"),
            "none": N_("No such walls"),
        }, _BAY_ROOF, (("de_site", "roof|both"),)),
        Limit("de_clearance", N_("Minimum PV distance from a wall without effective protection"),
              "m", ">=", 0.5, _BAY_ROOF, (("de_wall", "exposed"),)),
        Choice("de_facade", N_("Building class and storeys spanned by façade PV"), {
            "low": N_("Building class 1 or 2"),
            "three": N_("Building class 3"),
            "short": N_("Class 4 or 5, up to two storeys spanned"),
            "tall": N_("Class 4 or 5, more than two storeys spanned"),
        }, _BAY_WALL, (("de_site", "wall|both"),)),
        Choice("de_grid", N_("LV connection under VDE-AR-N 4105:2026-03"), {
            "rated": N_("Certified inverter ratings"),
            "reduced": N_("Permanent inverter derating claimed"),
            "other": N_("Other connection rules or edition"),
        }, _NA),
        Choice("de_sum", N_("Sum of maximum apparent powers of all inverters after verified permanent reductions"), {
            "low": N_("Up to 30 kVA"),
            "high": N_("Over 30 kVA"),
        }, _NA, (("de_grid", "rated|reduced"),)),
        Choice("de_export", N_("EEG building feed-in tariff up to 100 kW, commissioned 1 August to 31 December 2026"), {
            "part": N_("Partial export"),
            "full": N_("Full export"),
            "other": N_("Other period, capacity or sales arrangement"),
        }, _EEG),
    ),
    (
        Note(N_("Check the applicable Land provisions, permit and deviations before measuring fire clearances."),
             _BAY + " Art. 26, 30", (("de_law", "other"),), "warn"),
        Note(N_("Obtain the fire safety conditions for this installation from the building authority."),
             _BAY + " Art. 26, 30", (("de_site", "other"),), "warn"),
        Note(N_("Document prevention of fire spread to other building parts and neighbouring plots. Measure from "
                "each unprotected wall, regardless of tilt."),
             _BAY_ROOF, (("de_site", "roof|both"),), "warn"),
        Note(N_("Keep the wall section and evidence that it protects the PV system against fire spread."),
             _BAY_ROOF, (("de_wall", "protected"),)),
        Note(N_("Check fire spread on and within the external wall. Apply the class exemptions in paragraph 5."),
             _BAY_WALL, (("de_site", "wall|both"),), "warn"),
        Note(N_("Check special measures for cavities spanning storeys."),
             _BAY_WALL, (("de_facade", "three|short|tall"),), "warn"),
        Note(N_("Verify cladding, insulation, supports and ventilated cavities, including any documented "
                "exceptions under paragraphs 3 and 5."),
             _BAY_WALL, (("de_facade", "short|tall"),), "warn"),
        Note(N_("Obtain evidence that the PV system is flame retardant and does not shed burning parts or droplets."),
             _BAY_WALL, (("de_facade", "tall"),), "warn"),
        Note(N_("Check the full design rules and mark DC sections that remain live after isolation on the fire "
                "service plan."),
             "DFV PV 2010 PDF pp. 10-12 / DIN VDE 0100-712:2016-10 / VDE-AR-E 2100-712:2018-12", level="warn"),
        Note(N_("Document the reduced inverter rating, persistence through updates and restricted access. Keep "
                "the active export limit separate."),
             _NA, (("de_grid", "reduced"),), "warn"),
        Note(N_("Obtain the central grid and plant protection scheme and test report required above the threshold."),
             _NA, (("de_sum", "high"),), "warn"),
        Note(N_("Confirm the permitted protection arrangement and settings in the operator’s connection conditions."),
             _NA, (("de_sum", "low"),), "warn"),
        Note(N_("Request the applicable connection rules and protection settings from the operator."),
             _NA, (("de_grid", "other"),), "warn"),
        Note(N_("Check VAT eligibility by supply date, building use and location. Separate PV-specific costs "
                "from general roof works."),
             "BMF FAQ Photovoltaikanlagen (05.12.2026), UStG § 12(3)"),
        Note(N_("Check the partial export bands against the commissioning record. Separate self-consumption from "
                "metered exports."),
             _EEG, (("de_export", "part"),)),
        Note(N_("Verify the full export election and tariff bands. Keep that production separate from "
                "self-consumption savings."),
             _EEG, (("de_export", "full"),), "warn"),
        Note(N_("Obtain the tariff schedule or sales contract for the actual commissioning date and capacity."),
             _EEG, (("de_export", "other"),), "warn"),
    ),
    (
        StandardRef("BayBO Art. 30", "2026-05-01", "as_implemented",
                    "https://www.gesetze-bayern.de/Content/Pdf/BayBO-30?all=False"),
        StandardRef("BayBO Art. 26", "2026-05-01", "reference_only",
                    "https://www.gesetze-bayern.de/Content/Pdf/BayBO-26?all=False"),
        StandardRef("DFV PV", "2010", "reference_only",
                    "https://www.feuerwehrverband.de/app/uploads/2020/05/BSW_Feuerwehrbroschuere_2010.pdf"),
        StandardRef("DIN VDE 0100-712", "2016-10", "reference_only",
                    "https://www.dinmedia.de/de/norm/din-vde-0100-712/257820912"),
        StandardRef("VDE-AR-E 2100-712", "2018-12", "reference_only",
                    "https://www.vde-verlag.de/p/normen/vde-ar-e-2100-712-vde-ar-e-2100-712-anwendungsregel-2018-12/0100500-DE-PR"),
        StandardRef("VDE-AR-N 4105", "2026-03", "reference_only",
                    "https://www.vde.com/de/fnn/themen/tar/tar-niederspannung/erzeugungsanlagen-am-niederspannungsnetz-vde-ar-n-4105-2018"),
        StandardRef("BMF FAQ UStG § 12(3)", "2026-12-05", "reference_only",
                    "https://www.bundesfinanzministerium.de/Content/DE/FAQ/foerderung-photovoltaikanlagen.html?hl=de-DE"),
        StandardRef("EEG 2023", "2026-08/12", "reference_only",
                    "https://bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/ErneuerbareEnergien/EEG_Foerderung/start.html"),
    ),
)


_VKF = "VKF 2001-15de (01.01.2022)"
_BIPV = _VKF + " § 3.2.3(1-2) pp. 9, 13 / Swissolar STP v4.0 pp. 21, 51"
_SKIN = _VKF + " § 3.2(5) p. 9 / Swissolar STP v4.0 p. 21"
_RESCUE = _VKF + " § 4.3 p. 11"
_SWISS_WALL = "Swissolar / EnergieSchweiz 29.11.2024 §§ 4.4-4.9 pp. 1, 12-18"
_NE7 = "VSE/AES NA/EEA-NE7 CH 2025 §§ 2.1.2-4 p. 16, A.2.7 p. 51, E"
_ENERGY = "LEne Art. 15 / OFEN OEneR 11.2026 p. 2 (PDF 4)"
_FLOOR = "OEne Art. 12(1bis) 01.01.2026 / ElCom FAQ 16.06.2026 § 1.6 pp. 6-7"


_SWITZERLAND = Country(
    "ch", N_("Switzerland"), "Europe/Zurich",
    N_("Swiss PV roofs and ventilated façades. VKF examples require cantonal review. Confirm NE7 settings and "
       "export terms with the operator."),
    (
        Choice("ch_roof", N_("Roof installation"), {
            "integrated": N_("Roof-integrated PV"),
            "mounted": N_("PV mounted above the covering"),
            "none": N_("No roof PV"),
        }, _VKF + " § 3.2 pp. 8-9"),
        Choice("ch_hazard", N_("Room below roof-integrated PV"), {
            "risk": N_("Fire hazard room"),
            "normal": N_("No fire hazard room"),
        }, _BIPV, (("ch_roof", "integrated"),)),
        Choice("ch_base", N_("Installation substrate under roof-integrated PV"), {
            "rf1": N_("RF1 substrate"),
            "fuel": N_("Combustible substrate"),
            "none": N_("No substrate"),
        }, _BIPV, (("ch_roof", "integrated"),)),
        Choice("ch_area", N_("Extent of integrated PV and combustible substrate"), {
            "large": N_("Both exceed 1,200 m²"),
            "small": N_("Both at most 1,200 m²"),
            "mixed": N_("Areas on opposite sides of the threshold"),
        }, _BIPV, (("ch_base", "fuel"),)),
        Choice("ch_division", N_("Air cavity between PV and combustible substrate"), {
            "rf1": N_("Subdivided by RF1 barriers"),
            "other": N_("Undivided or another solution"),
        }, _BIPV, (("ch_area", "large"),)),
        Limit("ch_cell", N_("Largest cavity section"), "m²", "<=", 1200, _BIPV,
              (("ch_division", "rf1"),), advisory=True),
        Limit("ch_barrier", N_("Narrowest RF1 cavity barrier"), "m", ">=", 0.5, _BIPV,
              (("ch_division", "rf1"),), advisory=True),
        Choice("ch_surface", N_("Non-combustible top layer claimed for PV forming part of the roof covering"), {
            "rf1": N_("Glass/glass or glass/film module with RF1 weather face"),
            "other": N_("Different construction or evidence"),
        }, _SKIN, (("ch_roof", "integrated"),)),
        Limit("ch_films", N_("Total thickness of all film layers"), "mm", "<=", 1.5, _SKIN,
              (("ch_surface", "rf1"),), advisory=True),
        Choice("ch_facade", N_("Ventilated PV façade"), {
            "current": N_("Interim guide applies, 29 November 2024 to 31 December 2026 at the latest"),
            "other": N_("Other date or superseding provisions"),
            "none": N_("No ventilated PV façade"),
        }, _SWISS_WALL),
        Choice("ch_category", N_("Total building height and façade system category"), {
            "low": N_("Up to 11 m, category 0"),
            "recognised": N_("Over 11 m up to 30 m, category 0"),
            "mid": N_("Over 11 m up to 30 m, category 1"),
            "high": N_("Over 30 m up to 100 m, category 1 without projecting modules"),
            "two": N_("Over 11 m up to 100 m, category 2"),
            "mixed": N_("Several categories"),
            "other": N_("Over 100 m or other case"),
        }, _SWISS_WALL, (("ch_facade", "current"),)),
        Choice("ch_glass", N_("Category 1 module construction"), {
            "standard": N_("Glass/glass, standard thickness route"),
            "reduced": N_("Reduced glass with RF1 edge frame and, above 30 m, fire-resistant wall including windows"),
            "other": N_("Glass/film or other configuration"),
        }, _SWISS_WALL, (("ch_category", "mid|high"),)),
        *(Limit(key, N_("Thinner of the two glass panes"), "mm", ">=", thickness,
                _SWISS_WALL, conditions, advisory=True)
          for key, thickness, conditions in (
              ("ch_mid_glass", 4, (("ch_category", "mid"), ("ch_glass", "standard"))),
              ("ch_high_glass", 6, (("ch_category", "high"), ("ch_glass", "standard"))),
              ("ch_reduced_glass", 1.6, (("ch_glass", "reduced"),)),
          )),
        Limit("ch_frame", N_("Minimum RF1 edge frame thickness"), "mm", ">=", 1.5,
              _SWISS_WALL, (("ch_glass", "reduced"),), advisory=True),
        Choice("ch_ne7", N_("NE7 inverter generation, total rated power at the service connection"), {
            "a": N_("A2, over 800 W up to 250 kW"),
            "b": N_("B2, over 250 kW up to 36 MW"),
            "other": N_("Other power, mixed generation or other network level"),
        }, _NE7),
        Choice("ch_export", N_("Electricity purchase under Article 15 of the Energy Act"), {
            "quarter": N_("No price agreement in 2026"),
            "interval": N_("No price agreement from 1 January 2027"),
            "other": N_("Agreed price, other period or different regime"),
        }, _ENERGY),
        Choice("ch_minimum", N_("Installed capacity of the individual PV plant in 2026"), {
            "under": N_("Below 30 kW"),
            "band": N_("30 kW to below 150 kW"),
            "above": N_("150 kW or more"),
        }, _FLOOR, (("ch_export", "quarter"),)),
    ),
    (
        Note(N_("Check the cantonal fire decision. Preserve fire walls and allow smoke vents to open and be "
                "serviced, including in snow."),
             _VKF + " §§ 3.2.1, 3.2.3(4-5) p. 9", level="warn"),
        Note(N_("Document a continuous, dust-tight, walkable substrate separating the PV installation from the "
                "fire hazard room."),
             _BIPV, (("ch_hazard", "risk"),), "warn"),
        Note(N_("The VKF example above a fire hazard room does not allow the substrate to be omitted. Review the "
                "roof assembly."),
             _BIPV, (("ch_hazard", "risk"), ("ch_base", "none")), "warn"),
        Note(N_("Confirm the RF1 classification of the substrate in the assembly documentation."),
             _BIPV, (("ch_base", "rf1"),)),
        Note(N_("Resolve the different PV and substrate areas with the canton before selecting the VKF detail."),
             _BIPV, (("ch_area", "mixed"),), "warn"),
        Note(N_("The VKF solution uses an RF1 substrate or RF1 cavity subdivisions. Obtain the authority’s "
                "decision on the alternative."),
             _BIPV, (("ch_division", "other"),), "warn"),
        Note(N_("Obtain the fire classification of the complete roof covering. The VKF film criterion is inactive."),
             _SKIN, (("ch_surface", "other"),), "warn"),
        Note(N_("Document fire service access and external opening of the attic. The opening exception concerns "
                "roofs made of RF1 materials."),
             _RESCUE, (("ch_roof", "integrated|mounted"),), "warn"),
        Note(N_("Mark the PV system. Give responders a plan of modules, DC routes, inverters, switches and "
                "protection devices. Keep a copy accessible on site and update emergency plans."),
             _RESCUE, level="warn"),
        Note(N_("Confirm façade height, cavity barriers, cabling and system category with the cantonal authority."),
             _SWISS_WALL, (("ch_facade", "current"),), "warn"),
        Note(N_("Check category 0 conditions including module class RF3 (cr) or better, wall construction and "
                "technical protection."),
             _SWISS_WALL, (("ch_category", "low"),), "warn"),
        Note(N_("Obtain VKF recognition of the façade assembly or evidence of equivalence."),
             _SWISS_WALL, (("ch_category", "recognised"),), "warn"),
        Note(N_("Check the category 1 report, cavity and cable barriers and absence of optimisers and "
                "microinverters in the cavity."),
             _SWISS_WALL, (("ch_category", "mid|high"),), "warn"),
        Note(N_("Check high-rise eligibility under § 4.9.3 with a VKF expert. Projecting modules fall under "
                "category 2."),
             _SWISS_WALL, (("ch_category", "high"),), "warn"),
        Note(N_("Verify glass/glass classification of at least B-s3,d1. Confirm any reduced thickness exception "
                "in the report."),
             _SWISS_WALL, (("ch_glass", "standard|reduced"),), "warn"),
        Note(N_("Check eligibility for RF2 (cr) glass/film on a fire-resistant wall including windows, otherwise "
                "review the category."),
             _SWISS_WALL, (("ch_glass", "other"), ("ch_category", "mid")), "warn"),
        Note(N_("The high-rise category 1 route specifies glass/glass. Review the system category and need for "
                "fire tests."),
             _SWISS_WALL, (("ch_glass", "other"), ("ch_category", "high")), "warn"),
        Note(N_("Request a project-specific fire assessment. The height and category combinations in the interim "
                "guide do not cover this case."),
             _SWISS_WALL, (("ch_category", "other"),), "warn"),
        Note(N_("Obtain the fire test evidence for the category 2 assembly."),
             _SWISS_WALL, (("ch_category", "two"),), "warn"),
        Note(N_("Assess each façade zone separately and in combination with the others."),
             _SWISS_WALL, (("ch_category", "mixed"),), "warn"),
        Note(N_("Obtain current façade guidance and the cantonal decision. Do not extend the interim guide "
                "beyond its validity."),
             _SWISS_WALL, (("ch_facade", "other"),), "warn"),
        Note(N_("Check DC routing against earth faults and short circuits. Minimise string loops and run DC and "
                "bonding conductors together."),
             "SN 411000:2025 Amendment 02.2026 § 7.12.5.2.1.101-102 p. 861 (PDF 7)", level="warn"),
        Note(N_("For cables heated directly by the module underside, check sizing for at least 70 °C ambient. "
                "Verify cable protection through combustible or fire hazard areas."),
             "SN 411000:2025 Amendment 02.2026 § 7.12.5.2.3.101 pp. 861-862 (PDF 7-8)", level="warn"),
        Note(N_("Confirm Swiss protection settings in Annex E.1 and the disconnection scheme with the network "
                "operator."),
             _NE7, (("ch_ne7", "a"),), "warn"),
        Note(N_("Confirm Swiss protection settings in Annex E.2 and the disconnection scheme with the network "
                "operator."),
             _NE7, (("ch_ne7", "b"),), "warn"),
        Note(N_("Ask the network operator for classification, connection capacity and protection settings for "
                "this configuration."),
             _NE7, (("ch_ne7", "other"),), "warn"),
        Note(N_("Verify the quarterly average market price in the 2026 settlement."),
             _ENERGY, (("ch_export", "quarter"),)),
        Note(N_("Check the market price for each quarter-hour of export and the current minimum payment rules."),
             _ENERGY, (("ch_export", "interval"),), "warn"),
        Note(N_("Check the 2026 minimum payment with or without self-consumption under Article 12(1bis)(a)."),
             _FLOOR, (("ch_minimum", "under"),)),
        Note(N_("Check the minimum payment calculation for the actual self-consumption arrangement under Article "
                "12(1bis)(b) or (c)."),
             _FLOOR, (("ch_minimum", "band"),), "warn"),
        Note(N_("Check the settlement basis separately. The minimum for installations below 150 kW does not "
                "cover this band."),
             _FLOOR, (("ch_minimum", "above"),)),
        Note(N_("Record the applicable purchase agreement and settlement period."),
             _ENERGY, (("ch_export", "other"),)),
        Note(N_("Keep CHF export revenues, one-off incentives and cantonal tax deductions separate. Verify "
                "current tax treatment for the building."),
             "Swissolar Merkblatt 21009 (10/2023) pp. 1-3"),
    ),
    (
        StandardRef("VKF 2001-15de", "2022-01-01", "as_implemented",
                    "https://www.swissolar.ch/01_wissen/fachwissen/solarwaerme/merkblaetter/brandschutzmerkmal---solaranlagen.pdf"),
        StandardRef("Swissolar STP", "4.0", "reference_only",
                    "https://www.swissolar.ch/01_wissen/swissolar-publikationen/stp_solaranlagen_swissolar_v_4.0.pdf"),
        StandardRef("Swissolar Fassaden", "2024-11-29", "as_implemented",
                    "https://www.swissolar.ch/01_wissen/anlangenbetrieb/brandschutz/231026_swissolar_ubergangsdokument_brandschutz-fur-pv-anlagen-an-fassaden-de_v1-1-.pdf"),
        StandardRef("SN 411000", "2025 + 02/2026", "reference_only",
                    "https://www.electrosuisse.ch/wp-content/uploads/2026/04/NIN_2025_Amendment_Seiten_de.pdf"),
        StandardRef("NA/EEA-NE7 CH", "2025", "reference_only",
                    "https://www.strom.ch/sites/default/files/media/documents/20250627-be-netzanschluss-ne7.pdf"),
        StandardRef("ElCom FAQ", "2026-06-16", "reference_only",
                    "https://www.elcom.admin.ch/dam/fr/sd-web/weRgj22ICsTE/Fragen%20und%20Antworten%20zur%20Energiestrategie%202050%20ab%20Mantelerlass%20%283%29.pdf"),
        StandardRef("OFEN OEneR", "2026-11", "reference_only",
                    "https://pubdb.bfe.admin.ch/fr/publication/download/12907"),
        StandardRef("Swissolar 21009", "2023-10", "reference_only",
                    "https://www.swissolar.ch/01_wissen/fachwissen/photovoltaik/merkblaetter/21009d_merkblatt_steuerpraxis.pdf"),
    ),
)

COUNTRIES = (_AUSTRIA, _GERMANY, _SWITZERLAND)
