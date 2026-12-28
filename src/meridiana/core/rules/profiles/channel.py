"""National declarations for the UK, Belgium and the Netherlands."""

from meridiana.core.rules.profiles.national import Choice, Country, Limit, Note
from meridiana.core.rules.types import StandardRef
from meridiana.i18n import N_


_ENA = "ENA DG Connection Guide 03/2026, Table 1 pp. 12-13, p. 18, §§4.1-4.3 pp. 52-55"
_SEG = "Ofgem SEG (2026), Who is the scheme for? / How does the scheme work?"
_ADB = "England ADB vol. 1 (2019 + 2026), B4 §§10.11-10.21 pp. 83-84, §12"
_RC = "FPA RC62 v2 (2023), Foreword, §§2, 5.5.10-14, PDF pp. 6, 13, 20-21"
_GB_GRID = (("gb_nation", "eng|wal|sco"), ("gb_grid", "public"))
_LOCATION = N_("PV location on the building")
_CONNECTION = N_("Grid connection")
_PRESENCE = {"present": N_("At least one present"), "none": N_("None present")}
_ROOF = {"roof": N_("Roof"), "wall": N_("Façade"), "both": N_("Roof and façade")}
_GRID = {"public": N_("Parallel with the public distribution network"),
         "other": N_("Isolated system or another network")}


_UK = Country(
    "gb", N_("United Kingdom"), "Europe/London",
    N_("Building fire guidance by nation, insurer recommendations and separate grid and export routes for Great Britain and Northern Ireland."),
    (
        Choice("gb_nation", N_("UK nation"), {
            "eng": N_("England"), "wal": N_("Wales"),
            "sco": N_("Scotland"), "ni": N_("Northern Ireland"),
        }, "ADB B4 (England 2026, Wales 2020), Scotland Domestic 04/2026 §2.8, NI Booklet E 2024 §5"),
        Choice("gb_location", _LOCATION, _ROOF, _ADB + " / " + _RC),
        Choice("gb_wall", N_("England, regulation 7(4) building status"), {
            "relevant": N_("Relevant building confirmed, qualifying use and storey at least 18 m above ground"),
            "other": N_("Outside regulation 7(4)"),
        }, _ADB, (("gb_nation", "eng"), ("gb_location", "wall|both"))),
        Choice("gb_scope", N_("RC62 rooftop scope"), {
            "covered": N_("In scope, on-roof PV on a non-domestic or multi-residential building"),
            "home": N_("Single dwelling, detached or attached"),
            "integrated": N_("Roof-integrated PV forming part of the building envelope"),
            "other": N_("Other case outside the guidance"),
        }, _RC, (("gb_location", "roof|both"),)),
        Choice("gb_rc", N_("RC62 roof recommendation agreed with the insurer, measured on each side of the fire wall"), {
            "normal": N_("Ordinary fire spread risk"),
            "low": N_("Non-combustible roof throughout, low PV fire spread and minimal or no burning droplets"),
            "town": N_("Documented town-centre exception under §5.5.12"),
            "other": N_("No such wall or different insurance conditions"),
        }, _RC, (("gb_scope", "covered"),)),
        Limit("gb_standard_gap", N_("RC62 ordinary risk, shortest module setback on either side"), "m", ">=", 2.5,
              _RC, (("gb_rc", "normal"),), advisory=True),
        Limit("gb_reduced_gap", N_("RC62 reduced clearance, shortest module setback on either side"), "m", ">=", 1.2,
              _RC, (("gb_rc", "low|town"),), advisory=True),
        Choice("gb_grid", _CONNECTION, _GRID, _ENA + " / NIE G98/NI Stage 1 (2026)"),
        Choice("gb_route", N_("New GB connection from 27 April 2019, including existing generation and storage at each premises"), {
            "single": N_("Single premises, public LV, fully G98 type tested, aggregate ≤16 A per phase"),
            "multi": N_("Planned group in a close area, public LV, fully G98 type tested, aggregate ≤16 A per phase at each premises"),
            "other": N_("Above 16 A per phase, other voltage or outside G98 type testing"),
            "review": N_("Legacy installation, extension or mixed case"),
        }, _ENA + ", pp. 50, 72", _GB_GRID),
        Choice("gb_seg", N_("GB solar export under SEG from 1 January 2020"), {
            "candidate": N_("PV capacity up to and including 5 MW, SEG being considered"),
            "other": N_("Above 5 MW or outside SEG"),
        }, _SEG, _GB_GRID),
    ),
    (
        Note(N_("Check the applicable BS 7671 edition, PV circuit design, isolation and inspection records."),
             "BSI BS 7671:2018+A4:2026, §712 (15.04.2026)"),
        Note(N_("Check the dwelling roof assembly against B4 section 12 and the relevant boundary distance. Verify the applicable amendment and transition dates."),
             _ADB, (("gb_nation", "eng"), ("gb_location", "roof|both"))),
        Note(N_("For wall-mounted panels, document A1 or A2-s1,d0 for materials in scope and justify each regulation 7(3) exemption separately."),
             _ADB, (("gb_wall", "relevant"),), "warn"),
        Note(N_("Check B4 and the restriction on relevant metal composites even outside regulation 7(4)."),
             _ADB, (("gb_wall", "other"),)),
        Note(N_("For Welsh dwellinghouses check external walls, separation and roof covering under Welsh B4. Confirm the building use and current amendments."),
             "Wales ADB vol. 1 (2006 + 2020), B4 §§9-11", (("gb_nation", "wal"),)),
        Note(N_("For domestic work under the April 2026 handbook, include solar panels in the roof covering assessment. Check boundary distance and glazing thickness."),
             "Scotland Domestic Handbook 04/2026 §2.8, Annex 2.C, PDF p. 131", (("gb_nation", "sco"), ("gb_location", "roof|both"))),
        Note(N_("Check Northern Ireland external fire spread provisions for the wall and roof assembly and distance to neighbouring buildings."),
             "NI Technical Booklet E (2012 + 2022/2024), reg. 36, §5 p. 132", (("gb_nation", "ni"),)),
        Note(N_("Confirm the applicable fire guidance for the building use and façade system with Scottish building standards."),
             "Scotland Domestic Handbook 04/2026 §2.7 p. 128", (("gb_nation", "sco"), ("gb_location", "wall|both"))),
        Note(N_("Keep arrays off fire barriers. Document fire protection at cable crossings and mechanical protection of live DC routes."),
             _RC, (("gb_rc", "normal|low|town"),)),
        Note(N_("Confirm adjacency to town-centre shops or offices, infeasibility with ordinary setbacks and evidence that spread across buildings is unlikely."),
             _RC, (("gb_rc", "town"),), "warn"),
        Note(N_("Obtain G98 type test evidence and the signed Form B. Check installer notification to the network operator within 28 days of commissioning."),
             _ENA, (("gb_route", "single"),)),
        Note(N_("Submit the group application before installation and check each commissioning notice within 28 days, including the commissioning day."),
             _ENA, (("gb_route", "multi"),), "warn"),
        Note(N_("Confirm the G99 route and protection settings with the network operator before connection. Review existing units separately."),
             _ENA + ", §§7-8, p. 72", (("gb_route", "other|review"),), "warn"),
        Note(N_("Record the agreed export capacity and any G100 import or export limitation scheme separately from installed capacity."),
             "ENA DG Connection Guide 03/2026 p. 33, G100", _GB_GRID),
        Note(N_("Check SEG eligibility, export meter readings, positive supplier rate in GBP and contract term. Keep standing charges separate."),
             _SEG + " / Ofgem Price Cap Q4 2026, standing charges", (("gb_seg", "candidate"),)),
        Note(N_("Obtain the export agreement before valuing exported energy."), _SEG, (("gb_seg", "other"),)),
        Note(N_("Check the NIE Networks procedure and G98/NI commissioning form where applicable. Obtain local export terms separately from GB schemes."),
             "NIE Networks G98/NI Stage 1 (2026) / " + _SEG, (("gb_nation", "ni"), ("gb_grid", "public")), "warn"),
        Note(N_("Check the supply date, installation contract and qualifying use before applying VAT relief. Recheck the rate from 1 April 2027."),
             "HMRC VAT Notice 708/6 (2026), §§2.1-2.3, 2.11, 2.21-22"),
    ),
    (
        StandardRef("gb-rc62", "v2 2023", "as_implemented", "https://solarenergyuk.org/wp-content/uploads/2023/02/RC62-Recommendations-for-fire-safety-with-PV-panel-installations-3.pdf"),
        StandardRef("gb-adb", "2019 + 2026", "reference_only", "https://assets.publishing.service.gov.uk/media/6aa3bb335f6e942efe37f150/AD_B1_2026.pdf"),
        StandardRef("gb-wales", "2006 + 2020", "reference_only", "https://www.gov.wales/sites/default/files/publications/2026-08/building-regulations-guidance-part-b-fire-safety-volume-1-dwellinghouses.pdf"),
        StandardRef("gb-scotland", "04/2026", "reference_only", "https://www.gov.scot/binaries/content/documents/govscot/publications/advice-and-guidance/2026/03/building-standards-technical-handbook-domestic-april-2026-pdf/documents/building-standards-technical-handbook-domestic-april-2026-pdf/building-standards-technical-handbook-domestic-april-2026-pdf/govscot%3Adocument/Building%2BStandards%2BTechnical%2BHandbook%2B-%2BDomestic%2B%2528April%2B2026%2529.pdf"),
        StandardRef("gb-ni-e", "2012 + 2024", "reference_only", "https://www.finance-ni.gov.uk/sites/default/files/2024-11/Track%20changes%20TBE%20for%20publication%20-%20Final_3.pdf"),
        StandardRef("gb-bs7671", "2018+A4:2026", "reference_only", "https://knowledge.bsigroup.com/products/requirements-for-electrical-installations-iet-wiring-regulations-9"),
        StandardRef("gb-ena", "03/2026", "reference_only", "https://www.spenergynetworks.co.uk/userfiles/file/DG_Guide_2026.pdf"),
        StandardRef("gb-nie", "Stage 1", "reference_only", "https://www.nienetworks.co.uk/documents/connections/g98-stage-1-commissioning-confirmation-form"),
        StandardRef("gb-seg", "2026", "reference_only", "https://www.ofgem.gov.uk/environmental-and-social-schemes/smart-export-guarantee-seg"),
        StandardRef("gb-ofgem-cap", "Q4 2026", "reference_only", "https://www.ofgem.gov.uk/your-energy-supply/your-energy-bill/energy-price-cap-unit-rates-and-standing-charges"),
        StandardRef("gb-vat", "708/6", "reference_only", "https://www.gov.uk/guidance/vat-on-energy-saving-materials-and-heating-equipment-notice-7086"),
    ),
)


_AR = "AR 07.07.1994 coord. 20.05.2022, ann. 5/1 §§6, 8 p. 236"
_RAND = "Brandweer Zone Rand, Opslagplaatsen voor gevaarlijke goederen v1.0, §§1.2-3, 10, 12 pp. 6-7, 31, 33"
_RGIE = "RGIE Livre 1, 15.09.2026, §§7.112.1-4 p. 270"
_C10 = "Synergrid C10/11 ed. 2.4 (15.10.2025), §§4.1.7, 5, 7.5-6 pp. 19-20, 24, 37-40"
_WALLONIA = "CWaPE FAQ 5205, 24.09.2025"
_STORE = (("be_store", "x|yz"),)
_HOME = (("be_rgie", "home"),)
_CLEARANCE = 2.0
_GRID_TEST = _HOME + (("be_grid", "public"),)


_BE = Country(
    "be", N_("Belgium"), "Europe/Brussels",
    N_("Federal electrical and fire provisions, regional export arrangements and local rules for hazardous goods warehouses in Zone Rand."),
    (
        Choice("be_region", N_("Belgian region"), {
            "fl": N_("Flanders"), "wa": N_("Wallonia"), "bru": N_("Brussels-Capital"),
        }, "Vlaanderen Terugleveringscontract / BRUGEL FAQ 505 (2026) / " + _WALLONIA),
        Choice("be_location", _LOCATION, _ROOF, _AR),
        Choice("be_zone", N_("Fire service responsible for the roof"), {
            "rand": N_("Brandweer Zone Rand"), "other": N_("Other fire service"),
        }, _RAND, (("be_region", "fl"), ("be_location", "roof|both"))),
        Choice("be_store", N_("Zone Rand §1.2 scope confirmed for a new covered hazardous goods warehouse or extension with permit application"), {
            "x": N_("Type X, standard §10 design"),
            "yz": N_("Type Y or Z, standard §10 design"),
            "equiv": N_("Equivalent design under §12, including partial departures"),
            "other": N_("Other premises or guidance only"),
        }, _RAND, (("be_zone", "rand"),)),
        Limit("be_side", N_("Longest field dimension across all lengths and widths"), "m", "<=", 40, _RAND, _STORE),
        Limit("be_edge", N_("Shortest distance from a PV field to the roof edge"), "m", ">=", _CLEARANCE, _RAND, _STORE),
        Choice("be_fields", N_("PV fields on the warehouse roof"), {
            "one": N_("One field"), "many": N_("Two or more fields"),
        }, _RAND, _STORE),
        Limit("be_gap", N_("Minimum clear distance between fields"), "m", ">=", 2.5,
              _RAND, (("be_fields", "many"),)),
        Choice("be_features", N_("Compartment walls, smoke and heat vents or rooflight strips"), _PRESENCE, _RAND, _STORE),
        Limit("be_clear", N_("Shortest field clearance to any of these features"), "m", ">=", _CLEARANCE,
              _RAND, (("be_features", "present"),)),
        Choice("be_cross", N_("Cable routing at compartment walls"), {
            "over": N_("Cables cross over a compartment wall"),
            "none": N_("No crossing over a wall"),
        }, _RAND, (("be_features", "present"),)),
        Limit("be_cover", N_("Shortest length of closed non-combustible cable protection on either side"),
              "m", ">=", 2, _RAND, (("be_cross", "over"),)),
        Choice("be_rgie", N_("RGIE Book 1 inspection under the edition effective from 1 November 2026"), {
            "home": N_("Domestic LV PV up to and including 10 kVA"),
            "other": N_("Other scope or earlier edition"),
        }, _RGIE),
        Choice("be_frame", N_("Earthing of metal module frames and supports"), {
            "protected": N_("Mechanically protected conductor"),
            "bare": N_("Conductor without mechanical protection"),
            "excluded": N_("Manufacturer prohibits earthing or no metal parts in scope"),
        }, _RGIE, _HOME),
        Limit("be_protected", N_("Minimum protected earthing conductor cross-section"), "mm²", ">=", 2.5, _RGIE, (("be_frame", "protected"),)),
        Limit("be_unprotected", N_("Minimum unprotected earthing conductor cross-section"), "mm²", ">=", 4, _RGIE, (("be_frame", "bare"),)),
        Choice("be_grid", _CONNECTION, _GRID, _C10),
        Limit("be_trip", N_("Measured automatic disconnection time on loss of distribution voltage"),
              "s", "<", 5, _RGIE, _GRID_TEST),
        Choice("be_c10", N_("C10/11 edition 2.4, maximum AC capacity including existing units"), {
            "small": N_("Small installation meeting all §4.1.7 conditions"),
            "under": N_("Other installation up to and including 30 kVA"),
            "over": N_("Above 30 kVA"),
            "special": N_("Special case under §2.2 or different edition"),
        }, _C10, (("be_grid", "public"),)),
        Choice("be_exception", N_("Section 7.5.2 exemption for every generating unit"), {
            "all": N_("Approved units, automatic disconnection per C.1 and approved single-fault tolerant external systems where used"),
            "no": N_("One or more conditions unmet"),
        }, _C10, (("be_c10", "under"),)),
        Choice("be_compensation", N_("Walloon prosumer, energy compensation period and certification"), {
            "original": N_("Through 31 December 2030, certified before 2024 and unchanged"),
            "modified": N_("Through 31 December 2030, certified before 2024 and expanded after 1 January 2024"),
            "other": N_("Other dates or circumstances"),
        }, _WALLONIA, (("be_region", "wa"), ("be_grid", "public"))),
        Choice("be_increase", N_("Final capacity increase over the original installation"), {
            "within": N_("Up to and including 1 kW"), "above": N_("More than 1 kW"),
        }, _WALLONIA, (("be_compensation", "modified"),)),
    ),
    (
        Note(N_("Check permit dates, local fire conditions and the applicable federal annex. For annex 5/1 roofs verify BROOF(t1), annex 1 §3bis3 alternatives or qualifying green roofs under annex 7 §5."),
             _AR, (("be_location", "roof|both"),)),
        Note(N_("Check façade classification by building height and assembled system under the provisions applicable to the permit."),
             _AR, (("be_location", "wall|both"),)),
        Note(N_("Confirm packaged goods in movable containers, stock above daily use or continuous transit, VLAREM II class 2 storage threshold per compartment and temporary storage exclusions with Zone Rand."),
             _RAND, (("be_zone", "rand"),)),
        Note(N_("Check the fire safety report, separate inverter room under §4.1 and annual inspection by an approved body."), _RAND, _STORE),
        Note(N_("Obtain EI 60 evidence for the roof from outside to inside."), _RAND, (("be_store", "x"),), "warn"),
        Note(N_("List each departure and remaining requirement. Obtain documented approval of equivalent safety from the fire zone before filing the permit application."), _RAND, (("be_store", "equiv"),), "warn"),
        Note(N_("Verify the applicable RGIE chapter and inspection procedure separately."), _RGIE, (("be_rgie", "other"),)),
        Note(N_("Record conductor identification, live circuit warnings, RCD tests and module and inverter details in the inspection file."), _RGIE, _HOME),
        Note(N_("Also verify a cross-section at least equivalent to the AC supply protective conductor."), _RGIE, (("be_frame", "protected|bare"),), "warn"),
        Note(N_("Document the absence of metal parts in scope or retain the manufacturer’s prohibition."), _RGIE, (("be_frame", "excluded"),)),
        Note(N_("Check the approved inspection record for no generation into the network until voltage returns. This test concerns grid separation, not DC shutdown."),
             _RGIE, _GRID_TEST),
        Note(N_("Check C10/26 listing, the distributor’s connection procedure and the agreed injection limit."), _C10, (("be_c10", "small|under|over"),)),
        Note(N_("Check table 2 separately for generation and storage. Single-phase LV allows 5 kVA each unless the operator allows more. Three-phase LV and HV allow 10 kVA each. Check hybrid classification, power control and automatic isolation."), _C10, (("be_c10", "small"),)),
        Note(N_("Retain the evidence for each automatic isolator and check stricter RGIE provisions before relying on the relay exemption."), _C10, (("be_exception", "all"),)),
        *(Note(N_("Document the approved C10/21 or C10/23 decoupling relay and distributor settings."), _C10, condition, "warn")
          for condition in ((("be_c10", "over"),), (("be_exception", "no"),))),
        Note(N_("Confirm the applicable edition and special connection conditions with the distributor."), _C10, (("be_c10", "special"),), "warn"),
        Note(N_("Check the digital meter and export contract for energy injected after self-consumption."), "Vlaanderen, Terugleveringscontract (2026)", (("be_region", "fl"), ("be_grid", "public"))),
        Note(N_("Check eligibility and award of Brussels green certificates separately from the export contract."), "BRUGEL FAQ 505, Certificats Verts (2026)", (("be_region", "bru"),)),
        *(Note(N_("Verify energy compensation eligibility with the operator. Account for gross withdrawals and the prosumer network charge separately."), _WALLONIA, condition)
          for condition in ((("be_compensation", "original"),), (("be_increase", "within"),))),
        *(Note(N_("Do not assume Walloon compensation. Obtain the applicable settlement terms."), _WALLONIA, condition, "warn")
          for condition in ((("be_compensation", "other"),), (("be_increase", "above"),))),
        Note(N_("For residential renovation check evidence of at least ten years of use and the eligible work before applying reduced VAT."), "SPF Finances FAQ 2024 Q19 p. 10, AR 20 tab. A XXXI"),
    ),
    (
        StandardRef("be-vat", "FAQ 2024", "reference_only", "https://finances.belgium.be/sites/default/files/downloads/116-panneaux-solaires-chauffe-eaux-pompes-chaleur-reduction-temporaire-tva-2024.pdf"),
        StandardRef("be-rgie", "Livre 1, 15.09.2026", "as_implemented", "https://economie.fgov.be/sites/default/files/Files/Publications/files/RGIE-Annexe-Livre-1-Installations-a-basse-tenstion-et-a-tres-basse-tension-2026.pdf"),
        StandardRef("be-rand", "v1.0", "as_implemented", "https://www.brandweerzonerand.be/storage/files/richtlijn-opslagplaatsen-voor-gevaarlijke-goederen-v1-1709716961.pdf"),
        StandardRef("be-ar", "20.05.2022", "reference_only", "https://civieleveiligheid.be/sites/default/files/explorer/partie_s_incendie/1994-07-07r_normes_de_base_jaune_2022.pdf"),
        StandardRef("be-c10-11", "2.4", "reference_only", "https://www.synergrid.be/images/downloads/Technical_prescription_C10-11_ed2-4_20251015_tekst_FR.pdf"),
        StandardRef("be-cwape", "24.09.2025", "reference_only", "https://www.cwape.be/node/5205"),
        StandardRef("be-vlaanderen", "2026", "reference_only", "https://www.vlaanderen.be/bouwen-wonen-en-energie/elektriciteit-en-aardgas/energieleveranciers-en-energiecontracten/terugleveringscontract-voor-elektriciteit-die-u-zelf-produceert-en-op-het-distributienet-injecteert"),
        StandardRef("be-brugel", "2026", "reference_only", "https://brugel.brussels/themes/energies-renouvelables-11/faq-505"),
    ),
)


_BRW = "Brandweer Nederland, Advies veilige PV-systemen 12/2020, §§3.3.5-3.4.3 pp. 15-18"
_BBL = "IPLO, Bbl en woning 02/2026, ch. 3 pp. 59-60"
_RFG = "Netbeheer Nederland, Zonnepanelen (2026), Registratie / Lijst omvormers"
_NET = "Rijksoverheid, Salderingsregeling stopt in 2027 / Stb. 2025, 17 art. I B-C, V pp. 1-2, 4"
_RATE = "Energiewet art. 2.34(9), Stb. 2025, 17 p. 2 / ACM Stcrt. 2025, 43817 pp. 18, 20"
_LARGE = (("nl_roof", "narrow|wide"),)
_EUROPE = (("nl_territory", "eu"),)
_NL_ROOF = (("nl_location", "roof|both"),)


_NL = Country(
    "nl", N_("Netherlands"), "Europe/Amsterdam",
    N_("European Netherlands. Advisory fire clearances, grid evidence and small-connection settlement by billing period."),
    (
        Choice("nl_territory", N_("Project territory"), {
            "eu": N_("European Netherlands"),
            "other": N_("Outside the European Netherlands"),
        }, _BBL + " / " + _NET),
        Choice("nl_location", _LOCATION, _ROOF, _BBL + " / " + _BRW, _EUROPE),
        Choice("nl_roof", N_("Roof and fire separation for the Brandweer guidance"), {
            "row": N_("Standard terraced house, small roof at a fire separation"),
            "narrow": N_("Large roof, building less than 40 m wide"),
            "wide": N_("Large roof, building at least 40 m wide"),
            "other": N_("Other roof configuration"),
        }, _BRW, _NL_ROOF),
        Limit("nl_row", N_("Smallest clear strip on either side of the fire separation"), "m", ">=", 0.5,
              _BRW, (("nl_roof", "row"),), advisory=True),
        Limit("nl_side", N_("Longest side of any roof section between firebreaks"), "m", "<=", 40, _BRW, _LARGE, advisory=True),
        Choice("nl_breaks", N_("Firebreaks required by the proposed subdivision"), {
            "yes": N_("Multiple roof sections"),
            "no": N_("Single section"),
        }, _BRW, _LARGE),
        Limit("nl_strip", N_("Narrowest primary firebreak"), "m", ">=", 1, _BRW,
              (("nl_breaks", "yes"),), advisory=True),
        Limit("nl_cross", N_("Narrowest perpendicular firebreak"), "m", ">=", 2, _BRW,
              (("nl_roof", "wide"), ("nl_breaks", "yes")), advisory=True),
        Choice("nl_objects", N_("Roof penetrations such as rooflights or ventilation shafts"), _PRESENCE, _BRW, _NL_ROOF),
        Limit("nl_object_gap", N_("Minimum free space around roof penetrations"), "m", ">=", 1,
              _BRW, (("nl_objects", "present"),), advisory=True),
        Choice("nl_grid", N_("Grid registration and export"), {
            "small": N_("Active customer exporting own renewable electricity through a small connection"),
            "other": N_("Other grid connection"),
            "off": N_("Off-grid"),
        }, _RFG + " / " + _NET, _EUROPE),
        Choice("nl_period", N_("Settlement period, split bills at each change of regime"), {
            "net": N_("Through 31 December 2026"),
            "floor": N_("1 January 2027 to 31 December 2029"),
            "later": N_("From 1 January 2030"),
        }, _NET, (("nl_grid", "small"),)),
        Choice("nl_contract", N_("Supply and export agreement for this period"), {
            "same": N_("Same market participant, comparable positive supply price excluding VAT and energy tax"),
            "split": N_("Different market participants"),
            "review": N_("Non-positive or non-comparable price basis"),
        }, _RATE, (("nl_period", "floor"),)),
        Limit("nl_share", N_("Export compensation before fees as a share of the agreed tax-exclusive supply price"), "%", ">=", 50,
              _RATE, (("nl_contract", "same"),)),
    ),
    (
        Note(N_("This profile does not cover this territory. Obtain local fire, grid and settlement rules."), _BBL + " / " + _NET, (("nl_territory", "other"),), "warn"),
        Note(N_("For new homes check the roof assembly, boundary distance and any integrated panels under the Bbl. Verify the applicable provisions separately for existing buildings."), _BBL, _NL_ROOF),
        Note(N_("For new homes check façade height zones, fire classes and the complete wall system under the Bbl. Obtain product evidence for integrated PV."), _BBL, (("nl_location", "wall|both"),)),
        Note(N_("Check fire separation performance and avoid DC cable penetrations. Where unavoidable document fire stopping and cable protection. Assess wind exclusion zones separately."), _BRW, _NL_ROOF),
        Note(N_("Check both sides of the shared separation for in-roof and on-roof PV. A combined gap alone cannot establish the setback on each side."), _BRW, (("nl_roof", "row"),)),
        Note(N_("Align firebreaks with compartments. Keep the roof edge clear by at least the maximum panel height and check fire service access."), _BRW, _LARGE),
        Note(N_("For narrow buildings plan a transverse strip every 40 m along the length."), _BRW, (("nl_roof", "narrow"),)),
        Note(N_("Coordinate the wider strip with any dry riser connection and the safety region."), _BRW, (("nl_roof", "wide"), ("nl_breaks", "yes"))),
        Note(N_("Keep access to penetrations clear and check the fire performance of the surrounding roof covering."), _BRW, (("nl_objects", "present"),)),
        Note(N_("Obtain the applicable NEN 1010 text and check the LV photovoltaic design and inspection records."), "NEN 1010:2020+C1:2024, NEN 325089", _EUROPE),
        Note(N_("For exporting households and SMEs verify energieleveren.nl registration including inverter make and model. For RfG type A check the list or alternative evidence. Confirm export and transport rights with the operator."), _RFG, (("nl_grid", "small|other"),)),
        Note(N_("Verify annual netting up to electricity drawn from the grid and the separate surplus rate. Split periods spanning 2027."), _NET, (("nl_period", "net"),)),
        Note(N_("Value all exports separately from direct self-consumption. Check reasonable compensation, the non-negative weighted monthly average for small connections and separate export fees."), _NET, (("nl_period", "floor|later"),)),
        Note(N_("Check the two agreements separately. The combined-contract percentage test does not cover this arrangement."), _RATE, (("nl_contract", "split"),)),
        Note(N_("Request the supplier’s price calculation and verify the statutory floor directly for this price structure."), _RATE, (("nl_contract", "review"),), "warn"),
        Note(N_("Check current settlement terms after expiry of the temporary percentage floor."), _RATE, (("nl_period", "later"),)),
        Note(N_("Check residential VAT eligibility. Distinguish integrated panels sold with a new home from a separate supply and installation."), "Belastingdienst, Btw-tarief zonnepanelen (2026), Uitzondering nieuwbouwwoningen", _EUROPE),
        Note(N_("For energy cooperatives and owners’ associations check the SCE award and conditions before counting subsidy income."), "RVO, SCE Zon-PV, 01.10.2026", _EUROPE),
    ),
    (
        StandardRef("nl-brw", "12/2020", "as_implemented", "https://nipv.nl/wp-content/uploads/2022/03/20201201-BRWNL-Handreiking-risicobeheersing-Advies-veilige-PV-systemen.pdf"),
        StandardRef("nl-bbl", "02/2026", "reference_only", "https://iplo.nl/publish/pages/245968/infoblad-besluit-bouwwerken-leefomgeving-en-woning_200223-februari-2026-2-.pdf"),
        StandardRef("nl-nen1010", "2020+C1:2024", "reference_only", "https://www.nen.nl/nen-1010-2020-c1-2024-nl-325089"),
        StandardRef("nl-rfg", "2026", "reference_only", "https://www.netbeheernederland.nl/zonnepanelen-laadpalen-en-andere-aangesloten-objecten/zonnepanelen"),
        StandardRef("nl-saldering", "2026", "reference_only", "https://www.rijksoverheid.nl/themas/klimaat-milieu-en-natuur/energie-thuis/salderingsregeling"),
        StandardRef("nl-energiewet", "Stb. 2025, 17", "as_implemented", "https://zoek.officielebekendmakingen.nl/stb-2025-17.pdf"),
        StandardRef("nl-acm", "Stcrt. 2025, 43817", "reference_only", "https://zoek.officielebekendmakingen.nl/stcrt-2025-43817.pdf"),
        StandardRef("nl-btw", "2026", "reference_only", "https://www.belastingdienst.nl/wps/wcm/connect/bldcontentnl/belastingdienst/zakelijk/btw/tarieven_en_vrijstellingen/goederen_0_btw/btw-tarief-zonnepanelen"),
        StandardRef("nl-sce", "01.10.2026", "reference_only", "https://www.rvo.nl/subsidies-financiering/sce/zon-pv"),
    ),
)

COUNTRIES = (_UK, _BE, _NL)
