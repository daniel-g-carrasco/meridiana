"""Building PV declarations for Spain, mainland Portugal and mainland France."""

from meridiana.core.rules.profiles.national import Choice, Country, Limit, Note
from meridiana.core.rules.types import StandardRef
from meridiana.i18n import N_


_YES_NO = {"yes": N_("Yes"), "no": N_("No")}
_RSC = "RD 164/2025, RSCIEI, anexo IV §6.3"
_ES_SCOPE = "RD 164/2025, DT 1-2, DF 12, RSCIEI arts. 1-2, anexo IV §§6.1-6.3(a)"
_ES_D = _RSC + "(d,h)"
_ES_F = _RSC + "(f,h)"
_CTE = "CTE DB-SI (04.03.2025), SI 2 §1.4-6, p. 20"
_RD = "RD 244/2019 (27.11.2026), "
_ES_POWER = _RD + "arts. 3(h), 4.2(a), pp. 9, 12"
_ES_LV = _RD + "DF 2, ITC-BT-40 §4.3, anexo I, pp. 36-38"
_AEAT = "AEAT, Deducción por obras de mejora del consumo de energía primaria no renovable (05.12.2026), ¿Qué obras?"
_INDUSTRIAL = (("es_roof", "new|change"),)
_GROUPS = (("es_span", "over"),)
_COMP = (("es_mode", "comp"),)

_ES = Country(
    "es", N_("Spain"), "Europe/Madrid",
    N_("Industrial rooftop PV, CTE façades and grid-connected self-consumption in Spain."),
    (
        Choice("es_roof", N_("External rooftop PV affecting fire safety under RSCIEI 2025"), {
            "new": N_("New industrial site under the rules effective 10 May 2025"),
            "change": N_("Existing site, affected area subject to transitional provision 1(4)"),
            "legacy": N_("Earlier rules or transition still to assess"),
            "other": N_("Outside the industrial rooftop provisions"),
        }, _ES_SCOPE),
        Choice("es_exemption", N_("Application of §6.3(d) and (f)"), {
            "apply": N_("Apply both provisions"),
            "waiver": N_("Documented exemption for suitable fixed automatic suppression"),
            "review": N_("Alternative assessment or exemption pending"),
        }, _RSC + "(a,h)", _INDUSTRIAL),
        Choice("es_span", N_("Longest side of the PV installation"), {
            "over": N_("Over 45 m"), "within": N_("Up to 45 m"),
        }, _ES_D, (("es_exemption", "apply"),)),
        Limit("es_group", N_("Longest side across all panel groups"), "m", "<=", 45, _ES_D, _GROUPS),
        Limit("es_gap", N_("Narrowest clear strip between groups"), "m", ">=", 1.2, _ES_D, _GROUPS),
        Choice("es_area", N_("PV installation area"), {
            "large": N_("At least 500 m²"), "small": N_("Below 500 m²"),
        }, _ES_D, (("es_exemption", "apply"),)),
        Limit("es_perimeter", N_("Minimum clear width around the installation"),
              "m", ">=", 1, _ES_D, (("es_area", "large"),)),
        Limit("es_cover", N_("Minimum extension of the protective roof or layer beyond the array"),
              "m", ">=", 1, _ES_F, (("es_exemption", "apply"),)),
        Choice("es_facade", N_("Façade system under CTE DB-SI 2"), {
            "over": N_("Covers more than 10% of the façade"),
            "within": N_("Covers at most 10% of the façade"),
            "other": N_("No applicable CTE façade system"),
        }, _CTE),
        Choice("es_height", N_("Total façade height"), {
            "low": N_("Up to 10 m"), "mid": N_("Over 10 m up to 18 m"),
            "high": N_("Over 18 m"),
        }, _CTE, (("es_facade", "over"),)),
        Choice("es_base", N_("Façade base accessible to the public from grade or roof"),
               _YES_NO, _CTE, (("es_height", "low|mid"),)),
        Limit("es_base_height", N_("Height protected to at least B-s3,d0 at the base"),
              "m", ">=", 3.5, _CTE, (("es_base", "yes"),)),
        Choice("es_mode", N_("Grid-connected self-consumption"), {
            "zero": N_("No surplus export"),
            "collective": N_("Collective zero export with simplified compensation"),
            "comp": N_("Surplus export with simplified compensation requested"),
            "export": N_("Export without compensation"),
            "shared": N_("Shared surplus, main consumer"),
            "other": N_("Outside this self-consumption scheme"),
        }, _RD + "art. 4, pp. 12-13, art. 14.2, p. 21"),
        Limit("es_power", N_("Total associated generation capacity (PV uses maximum inverter powers)"),
              "kW", "<=", 100, _ES_POWER, _COMP),
        Choice("es_tax", N_("Claim for home non-renewable primary energy improvements"), {
            "energy": N_("Reduction in the consumption indicator"),
            "class": N_("Improvement to energy class A or B"),
            "none": N_("No such claim"),
        }, _AEAT),
        Limit("es_reduction", N_("Certified reduction in the non-renewable primary energy indicator"),
              "%", ">=", 30, _AEAT, (("es_tax", "energy"),), advisory=True),
    ),
    (
        Note(N_("Verify building use, permit and local fire requirements. Industrial roof dimensions are not "
                "applied here."),
             _ES_SCOPE, (("es_roof", "other"),), "warn"),
        Note(N_("Check construction and permit dates, the six-month option and the four-year commissioning "
                "deadline before selecting the industrial rules."),
             _ES_SCOPE, (("es_roof", "legacy"),), "warn"),
        Note(N_("Check sector-specific rules and exclusions for nuclear or radioactive sites, mining, "
                "agriculture and livestock, military sites and railway service facilities."),
             _ES_SCOPE, _INDUSTRIAL, "warn"),
        Note(N_("Record component fire risks, emergency isolation and fire service access. Check compartment "
                "lines, combustible parts and cable penetrations against the applicable figures."),
             _RSC + "(a-c,e,g), anexo II §§1,2,4, figs. 2.11-13, 2.15-16", _INDUSTRIAL, "warn"),
        Note(N_("Document protection of the floors below across the full array and margin, for example "
                "B_ROOF(t1) or a layer with equivalent performance."),
             _ES_F, (("es_exemption", "apply"),), "warn"),
        Note(N_("Keep evidence that fixed automatic suppression protects this PV system. The exemption covers "
                "only (d) and (f)."),
             _RSC + "(h)", (("es_exemption", "waiver"),)),
        Note(N_("Resolve the fire assessment before omitting grouping, perimeter or roof protection checks."),
             _RSC + "(a,h)", (("es_exemption", "review"),), "warn"),
        Note(N_("Check the façade system in end use for D-s3,d0 or better."), _CTE, (("es_height", "low"),), "warn"),
        Note(N_("Check the façade system in end use for C-s3,d0 or better."), _CTE, (("es_height", "mid"),), "warn"),
        Note(N_("Check the façade system in end use for B-s3,d0 or better."), _CTE, (("es_height", "high"),), "warn"),
        Note(N_("Check ventilated cavity insulation by height, fire barriers and public access at the base "
                "separately."),
             _CTE, (("es_facade", "over|within"),), "warn"),
        Note(N_("For LV distribution, record DC injection, overvoltage and anti-islanding protections. Check "
                "consumption and generation access separately with the operator."),
             _ES_LV + ", art. 7, pp. 15-16", (("es_mode", "zero|collective|comp|export|shared"),), "warn"),
        Note(N_("With LV generation and control, obtain the Annex I zero-export test evidence and the "
                "installer’s certificate, including for an HV connection."),
             _ES_LV, (("es_mode", "zero|collective"),), "warn"),
        Note(N_("For collective zero export, verify the agreement among all consumers and the allocation sent "
                "to the distributor in place of a producer contract."),
             _RD + "art. 14.2, 14.5, pp. 21-22", (("es_mode", "collective"),), "warn"),
        Note(N_("Check generation access and connection permits. For the exemption, document both capacity up "
                "to 15 kW and urbanised land with all required services."),
             _RD + "art. 7.1(b), p. 16", (("es_mode", "comp|export|shared"),), "warn"),
        Note(N_("Verify a single generator on the main consumer’s internal network and the common scheme "
                "chosen by the other consumers."),
             _RD + "art. 4.2(c), 4.3, p. 13", (("es_mode", "shared"),), "warn"),
        Note(N_("Confirm renewable supply, one supply contract including auxiliaries if required, a "
                "compensation agreement and no additional or specific remuneration."),
             _ES_POWER, _COMP, "warn"),
        Note(N_("Check market or regulated hourly terms. Cap the credit at imported energy cost per billing "
                "period of at most one month. Exclude other sales."),
             _RD + "art. 14.3, p. 21", (("es_mode", "comp|collective"),), "warn"),
        Note(N_("Check tax year and certificates from before work (at most two years earlier) and after "
                "completion. PV installation alone does not establish entitlement."),
             _AEAT, (("es_tax", "energy|class"),), "warn"),
    ),
    (
        StandardRef("AEAT IRPF", "2026-12-05", "reference_only",
                    "https://sede.agenciatributaria.gob.es/Sede/vivienda-otros-inmuebles/deducciones-obras-mejora-"
                    "eficiencia-energetica-viviendas/deduccion-obras-mejora-consumo-energia-renovable/que-obras-de"
                    "recho-deduccion.html"),
        StandardRef("RSCIEI", "RD 164/2025", "as_implemented",
                    "https://www.boe.es/buscar/act.php?id=BOE-A-2025-7190"),
        StandardRef("CTE DB-SI 2", "2025-03-04", "as_implemented",
                    "https://www.codigotecnico.org/pdf/Documentos/SI/DBSI_RSCIEI.pdf"),
        StandardRef("RD 244/2019", "2026-11-27", "as_implemented",
                    "https://www.boe.es/buscar/pdf/2019/BOE-A-2019-5089-consolidado.pdf"),
    ),
)

_SCIE_DATE = "Portaria 135/2020, arts. 5, 8, DR pp. 65-66, Portaria 1532/2008 art. 3"
_IRS = "CIRS art. 12(11)(a), AT (12/2025)"
_SCIE = "RT-SCIE, Portaria 1532/2008 (135/2020), art. 10, DR pp. 73-74"
_DL = "DL 15/2022 art. 11(2-7), DR pp. 14-15, DL 130/2026 pp. 7-8, arts. 9-10 p. 44"
_ER = "E-REDES, Anexo II (11/2026), I (b-d), p. 2"
_ERSE = "ERSE, Tarifas e preços 2026, quadros 3-39 ss., pp. 157-163"
_PT_MAIN = (("pt_scope", "main"),)
_PT_TALL = (("pt_roof", "tall"),)
_PT_GUARD = (("pt_roof", "slope"),)
_PT_NEW = (("pt_case", "new"),)

_PT = Country(
    "pt", N_("Portugal"), "Europe/Lisbon",
    N_("Mainland UPAC, building roof access and E-REDES interconnection protection."),
    (
        Choice("pt_scope", N_("Self-consumption unit (UPAC)"), {
            "main": N_("Mainland Portugal"),
            "other": N_("Autonomous region or outside UPAC"),
        }, _DL + ", " + _SCIE_DATE),
        Choice("pt_building", N_("Building licence application or prior notice under RT-SCIE"), {
            "current": N_("After 1 August 2020, 2020 rules apply"),
            "earlier": N_("By 1 August 2020 or another regime"),
            "none": N_("No building involved"),
        }, _SCIE_DATE, _PT_MAIN),
        Choice("pt_roof", N_("Building height and roof subject to RT-SCIE article 10"), {
            "tall": N_("Over 28 m, any roof"),
            "slope": N_("Over 9 m up to 28 m, not a terrace"),
            "other": N_("Up to 9 m or terrace up to 28 m"),
            "outside": N_("No roof subject to this article"),
        }, _SCIE, (("pt_building", "current"),)),
        Choice("pt_access", N_("Roof access under article 10(1)"), {
            "ordinary": N_("Ordinary access requirements"),
            "except": N_("Only one storey above the reference floor or single-family use type I"),
        }, _SCIE, (("pt_roof", "tall|slope|other"),)),
        Choice("pt_terrace", N_("Accessible terrace with only necessary building services equipment or structures"),
               _YES_NO, _SCIE, _PT_TALL),
        Limit("pt_occupied", N_("Total occupied share of usable terrace area"),
              "%", "<=", 50, _SCIE, (("pt_terrace", "yes"),)),
        Limit("pt_guard", N_("Minimum external guard height around the entire roof"),
              "m", ">=", 0.60, _SCIE, _PT_GUARD),
        Choice("pt_fixings", N_("Guard with metal or other fixing elements"),
               _YES_NO, _SCIE, _PT_GUARD),
        Limit("pt_opening", N_("Maximum guard opening spacing"),
              "m", "<=", 0.12, _SCIE, (("pt_fixings", "yes"),)),
        Choice("pt_case", N_("Start of the prior control procedure"), {
            "new": N_("After 28 August 2026, ordinary renewable UPAC only"),
            "review": N_("On or before 28 August 2026, environmental assessment or combined activities"),
        }, _DL + ", DGEG Aviso 130/2026", _PT_MAIN),
        Choice("pt_power", N_("Installed UPAC power and surplus injection into the public grid (RESP)"), {
            "micro": N_("Up to 800 W with injection excluded"),
            "inject": N_("Up to 800 W with injection possible"),
            "notify": N_("Over 800 W up to 30 kW"),
            "register": N_("Over 30 kW up to 1 MW"),
            "license": N_("Over 1 MW"),
        }, _DL, _PT_NEW),
        Choice("pt_grid", N_("Operator and connection terms"), {
            "eredes": N_("E-REDES, November 2026 Annex II applies"),
            "other": N_("Other operator, edition or connection arrangement"),
        }, _ER, _PT_MAIN),
        Choice("pt_installed", N_("Installed apparent power of the UPAC"), {
            "below": N_("Below 250 kVA"), "high": N_("At least 250 kVA"),
        }, _ER, (("pt_grid", "eredes"),)),
        Choice("pt_connection", N_("Connection power under the operator’s terms"), {
            "within": N_("Up to 100 kVA"), "over": N_("Over 100 kVA"),
        }, _ER, (("pt_installed", "below"),)),
        Choice("pt_resp", N_("Self-consumption through the RESP"), _YES_NO, _ERSE, _PT_MAIN),
        Choice("pt_irs", N_("Personal income tax exclusion for renewable UPAC surplus sales claimed"),
               _YES_NO, _IRS, _PT_MAIN),
    ),
    (
        Note(N_("Check the roof rules in force on the original filing date."),
             _SCIE_DATE, (("pt_building", "earlier"),), "warn"),
        Note(N_("Check the tax year, the 1 MW installed power ceiling and the annual EUR 1,000 exclusion "
                "across qualifying activities."),
             _IRS, (("pt_irs", "yes"),), "warn"),
        Note(N_("Check the regional procedure and local operator. The mainland UPAC checks do not cover this case."),
             _DL, (("pt_scope", "other"),), "warn"),
        Note(N_("Show roof access from every protected stair connected directly to the reference level."),
             _SCIE, (("pt_roof", "tall"), ("pt_access", "ordinary")), "warn"),
        Note(N_("Show access from common vertical routes or connected horizontal routes. A hatch is permitted."),
             _SCIE, (("pt_roof", "slope|other"), ("pt_access", "ordinary")), "warn"),
        Note(N_("The access exception concerns paragraph 1 alone. Check the remaining roof requirements "
                "separately."),
             _SCIE, (("pt_access", "except"),)),
        Note(N_("Provide an accessible terrace and justify each installation as necessary for building services."),
             _SCIE, (("pt_terrace", "no"),), "warn"),
        Note(N_("Verify the applicable regime with DGEG, including environmental review and any stricter "
                "procedure for combined activities."),
             _DL, (("pt_case", "review"),), "warn"),
        Note(N_("Document exclusion of surplus injection for the prior control exemption."),
             _DL, (("pt_power", "micro"),), "warn"),
        Note(N_("Obtain the prior notification receipt for the UPAC."),
             _DL, (("pt_power", "inject|notify"),), "warn"),
        Note(N_("Obtain prior registration and the operating certificate."),
             _DL, (("pt_power", "register"),), "warn"),
        Note(N_("Verify production and operating licences."),
             _DL, (("pt_power", "license"),), "warn"),
        Note(N_("For installations over 800 W, verify the installer’s or responsible technician’s qualifications."),
             "DL 15/2022 art. 84(1), DL 130/2026 p. 17", (("pt_power", "notify|register|license"),), "warn"),
        Note(N_("Check the applicable RTIEBT provisions. The 2015 guide shows a DC isolator at the inverter "
                "and residual voltage warnings on PV boards."),
             "DGEG CTE64 (03/2015) §§712.536.2.2.5, 712.536.2.2.5.1, p. 13", _PT_MAIN, "warn"),
        Note(N_("Obtain the applicable operator protection requirements and connection offer."),
             _ER, (("pt_grid", "other"),), "warn"),
        Note(N_("Confirm the dedicated interconnection protection exemption against both kVA ratings in the "
                "connection offer."),
             _ER, (("pt_connection", "within"),), "warn"),
        *(Note(N_("Provide interconnection protection and confirm settings with E-REDES."), _ER, when, "warn")
          for when in ((("pt_installed", "high"),), (("pt_connection", "over"),))),
        Note(N_("Verify the applicable tariff year, voltage level, time band and CIEG treatment for shared "
                "energy over the public grid."),
             _ERSE, (("pt_resp", "yes"),), "warn"),
        Note(N_("For collective use, verify allocation rules, surplus sales and revenue distribution in the "
                "internal agreement."),
             "DL 15/2022 art. 86(1), DL 130/2026 p. 17", _PT_NEW),
    ),
    (
        StandardRef("CIRS art. 12", "2025-12", "reference_only",
                    "https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/codigos_tributarios/cirs_rep/ra/Pa"
                    "ges/irs12ra_202512.aspx?print=true"),
        StandardRef("RT-SCIE", "135/2020", "as_implemented", "https://files.dre.pt/1s/2020/06/10700/0000200214.pdf"),
        StandardRef("DL 15/2022", "2022-01-14", "reference_only",
                    "https://files.dre.pt/1s/2022/01/01000/0000300185.pdf"),
        StandardRef("DL 130/2026", "2026-06-29", "as_implemented",
                    "https://eur-lex.europa.eu/legal-content/PT/TXT/PDF/?uri=NIM%3A202604733"),
        StandardRef("DGEG Aviso 130/2026", "2026-08-28", "reference_only",
                    "https://www.dgeg.gov.pt/pt/areas-setoriais/energia/energia-eletrica/producao-de-energia-eletrica/"
                    "producao-descentralizada-autoconsumo-e-upp-mp-mn/autoconsumo-e-cer/5-autoconsumo-coletivo-e-cer/"),
        StandardRef("E-REDES II", "2026-11", "as_implemented",
                    "https://www.e-redes.pt/sites/eredes/files/2026-11/Anexo%20II%20-%20Condicoes%20Tecnicas%20-%2"
                    "0Protecoes%20de%20Interligacao%20e%20Sistema%20de%20Oscilopertubografia_BESS.pdf"),
        StandardRef("CTE64 UPAC", "2015-03", "reference_only", "https://www.dgeg.gov.pt/media/re2mjcom/i012821.pdf"),
        StandardRef("ERSE", "2026", "reference_only",
                    "https://www.erse.pt/media/irglmtt3/tarifas-e-pre%C3%A7os-se-2026.pdf"),
    ),
)

_ICPE = "Arrêté 04.10.2010, section V (28.02.2022), "
_FR_SCOPE = _ICPE + "arts. 29, 44"
_FR_FIRE = _ICPE + "arts. 32, 44"
_FR_CUT = _ICPE + "art. 38"
_ENEDIS = "Enedis MOP-RES_057E (25.08.2026), pp. 1, 15, 21-22, 30"
_S21 = "EDF OA S21, La puissance maximale, arrêtés 06.10.2025, 01.06.2026"
_VAT = "DILA Service Public F36490/1, Coût de l’installation (01.12.2026)"
_FR_MAIN = (("fr_area", "main"),)
_FR_NEW = (("fr_date", "prior|current"),)
_FR_ROOF = (("fr_mount", "roof|both"),)
_FR_FACADE = (("fr_mount", "facade|both"), ("fr_risk", "yes"))
_FR_CABLE = (("fr_cable", "wrap"),)
_FR_DEVICE = (("fr_device", "yes"),)

_FR = Country(
    "fr", N_("France"), "Europe/Paris",
    N_("Mainland France, authorised ICPE buildings, Enedis connection and S21 applications."),
    (
        Choice("fr_area", N_("French territory"), {
            "main": N_("Continental metropolitan France"),
            "other": N_("Corsica or overseas"),
        }, _S21),
        Choice("fr_icpe", N_("Authorised ICPE and PV impact assessment"), {
            "in": N_("Authorised ICPE within section V, no exclusion"),
            "excluded": N_("Heading 2101–2150 or 3660, or analysis showing no significant impact"),
            "other": N_("Other regime, including ordinary housing"),
        }, _FR_SCOPE, _FR_MAIN),
        Choice("fr_date", N_("Date the prefect received the modification or operating application including PV"), {
            "old": N_("Before 1 July 2016"),
            "early": N_("1 July 2016 to 30 June 2017"),
            "prior": N_("1 July 2017 to 31 August 2022"),
            "current": N_("From 1 September 2022"),
        }, _FR_SCOPE + ", arts. 32, 38", (("fr_icpe", "in"),)),
        Choice("fr_mount", N_("PV location on the assessed structure"), {
            "roof": N_("Roof only"), "facade": N_("Façade only"),
            "both": N_("Roof and façade"),
            "ground": N_("Ground-mounted"),
        }, _FR_FIRE, _FR_NEW),
        Choice("fr_risk", N_("Building, awning or canopy housing a fire risk zone identified in the hazard study"),
               _YES_NO, _FR_FIRE, (("fr_mount", "roof|facade|both"),)),
        Choice("fr_wall", N_("Specified REI separating walls at roof level"),
               _YES_NO, _FR_FIRE, _FR_ROOF),
        Limit("fr_panels", N_("Closest panel to a specified REI wall, considering both sides"),
              "m", ">", 5, _FR_FIRE, (("fr_wall", "yes"),)),
        Choice("fr_cable", N_("Cable routing at specified REI walls"), {
            "normal": N_("Ordinary routing"),
            "wrap": N_("Technical and operating constraints require protected cables in the strip"),
            "none": N_("No roof cables"),
        }, _FR_FIRE, (("fr_wall", "yes"),)),
        Limit("fr_cables", N_("Closest cable to a specified REI wall, considering both sides"),
              "m", ">", 5, _FR_FIRE, (("fr_cable", "normal"),)),
        Limit("fr_hours", N_("Minimum fire resistance of cable wrapping"),
              "h", ">=", 2, _FR_FIRE, _FR_CABLE),
        Limit("fr_wrap", N_("Shortest protected cable extent on either side of the wall"),
              "m", ">=", 5, _FR_FIRE, _FR_CABLE),
        Choice("fr_device", N_("Roof areas reserved for prescribed safety devices"),
               _YES_NO, _ICPE + "arts. 28, 32", _FR_ROOF + (("fr_date", "current"),)),
        Limit("fr_strip", N_("Minimum panel-free strip around each safety device"),
              "m", ">=", 1, _FR_FIRE, _FR_DEVICE),
        Limit("fr_path", N_("Minimum panel-free maintenance path width"),
              "m", ">=", 1, _FR_FIRE, _FR_DEVICE),
        Choice("fr_smoke", N_("Conductive PV parts above façade smoke vents"),
               _YES_NO, _FR_FIRE, _FR_FACADE),
        Limit("fr_vertical", N_("Minimum vertical clearance above smoke vents"),
              "m", ">=", 2, _FR_FIRE, (("fr_smoke", "yes"),)),
        Choice("fr_grid", N_("PV connection application"), {
            "lv": N_("Enedis above 36 kVA, LV"),
            "mv": N_("Enedis above 36 kVA, MV (HTA)"),
            "other": N_("Other power, network or operator"),
        }, _ENEDIS, _FR_MAIN),
        Choice("fr_s21", N_("S21 complete connection request (DCR)"), {
            "legacy": N_("Before 22 September 2025"),
            "prior": N_("22 September 2025 to 4 June 2026"),
            "current": N_("From 5 June 2026"),
            "none": N_("No S21 request"),
        }, _S21, _FR_MAIN),
        Choice("fr_vat", N_("Reduced VAT requested for residential self-consumption with surplus sales"),
               _YES_NO, _VAT, _FR_MAIN),
    ),
    (
        Note(N_("Check the current VAT conditions, including the 9 kWp limit, module evidence, energy "
                "management and RGE qualification. Review the whole quote if it includes a battery."),
             _VAT, (("fr_vat", "yes"),), "warn"),
        Note(N_("Check local fire, operator and purchase rules for this territory separately."),
             _S21, (("fr_area", "other"),), "warn"),
        Note(N_("Retain the ICPE heading or impact analysis supporting exclusion. Establish the applicable "
                "site rules."),
             _FR_SCOPE, (("fr_icpe", "excluded"),), "warn"),
        Note(N_("Identify occupancy, department and applicable fire rules before setting PV clearances."),
             _FR_SCOPE, (("fr_icpe", "other"),), "warn"),
        Note(N_("For existing equipment, check the article 44 timetable, including emergency isolation under "
                "article 38."),
             _FR_SCOPE, (("fr_date", "old"),), "warn"),
        Note(N_("Review article 32 individually. Its third paragraph has a later start date under article 44."),
             _FR_FIRE, (("fr_date", "early"),), "warn"),
        Note(N_("Assess ground-mounted equipment under the ICPE permit and section V separately."),
             _FR_SCOPE, (("fr_mount", "ground"),), "warn"),
        Note(N_("Keep the hazard study, explosion assessment and intervention plans. Check the full LV "
                "standard and article 36 for the actual grid and storage configuration."),
             _ICPE + "arts. 30-31, 36, AFNOR NF C 15-100-1 (08/2024)", (("fr_date", "early|prior|current"),), "warn"),
        Note(N_("Verify the complete roof and PV assembly for the required roof fire resistance and at least "
                "B_ROOF(t3). Check the d0 provisions and insulation exception."),
             _FR_FIRE, _FR_ROOF + (("fr_risk", "yes"),), "warn"),
        Note(N_("Confirm the façade with PV retains the required façade fire resistance."),
             _FR_FIRE, _FR_FACADE, "warn"),
        Note(N_("Mark the protection strips on both sides. Keep panels and ordinary cables off the strips."),
             _FR_FIRE, (("fr_wall", "yes"),), "warn"),
        Note(N_("Document why the crossing is unavoidable and provide the cable protection test report. The "
                "exception excludes panels."),
             _FR_FIRE, _FR_CABLE, "warn"),
        Note(N_("Keep panels and cables off reserved roof surfaces. Check device operation and access for "
                "replacement."),
             _FR_FIRE, _FR_DEVICE, "warn"),
        Note(N_("Group grid and production emergency controls where responders always have access. Verify "
                "effective DC, battery and grid disconnection by indicator. Isolate DC near panels, on the "
                "roof for rooftop PV."),
             _FR_CUT, (("fr_date", "early|prior|current"),), "warn"),
        Note(N_("Document simultaneous all-pole emergency disconnection."),
             _FR_CUT, (("fr_date", "current"),), "warn"),
        Note(N_("Check the LV connection offer and decoupling protection. For integrated protection obtain NF "
                "EN 50549-1 evidence."),
             _ENEDIS, (("fr_grid", "lv"),), "warn"),
        Note(N_("Check the HTA connection offer and decoupling protection. For integrated protection obtain NF "
                "EN 50549-2 evidence."),
             _ENEDIS, (("fr_grid", "mv"),), "warn"),
        Note(N_("Obtain the applicable operator form and protection settings for the requested connection power."),
             _ENEDIS, (("fr_grid", "other"),), "warn"),
        Note(N_("Keep the original S21 contract and verify the rules at the DCR date before applying later "
                "amendments."),
             _S21, (("fr_s21", "legacy"),), "warn"),
        Note(N_("Check S21 eligibility, including the 100 kWp ceiling and aggregation of P and Q, against the "
                "DCR and contract."),
             _S21, (("fr_s21", "prior|current"),), "warn"),
        Note(N_("Verify a single metering point per new installation and the applicable surplus price, "
                "indexation and annual energy cap."),
             _S21, (("fr_s21", "current"),), "warn"),
    ),
    (
        StandardRef("ICPE section V", "2010-10-04 / 2022-02-28", "as_implemented",
                    "https://aida.ineris.fr/reglementation/arrete-041010-relatif-a-prevention-risques-accidentels-"
                    "sein-installations-classees"),
        StandardRef("Enedis MOP-RES_057E", "2026-08-25", "reference_only",
                    "https://www.enedis.fr/media/1976/download"),
        StandardRef("DILA F36490/1", "2026-12-01", "reference_only",
                    "https://www.service-public.gouv.fr/particuliers/vosdroits/F36490/1"),
        StandardRef("NF C 15-100-1", "2024-08", "reference_only",
                    "https://www.boutique.afnor.org/fr-fr/norme/nf-c151001/fa186953/423384"),
        StandardRef("EDF OA S21", "2026-06-05", "reference_only", "https://www.edf-oa.fr/le-contrat-s21"),
    ),
)

COUNTRIES = (_ES, _PT, _FR)
