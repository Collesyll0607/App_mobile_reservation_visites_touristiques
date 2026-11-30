"""
Générateur du Mémoire Officiel d'Ingénierie Logicielle (Licence 3)
Université Assane Seck de Ziguinchor (UASZ)
Auteurs : Collé SYLL (202300489) & Ndeye Thiamba FAYE (202300488)
Encadrant : M. Lamine FATY, Enseignant-Chercheur, Département Informatique
"""

import os
import pypdf
import docx
from docx.shared import Inches as DocxInches, Pt as DocxPt, RGBColor as DocxRGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, Image as RLImage, HRFlowable
)
from reportlab.pdfgen import canvas

# Couleurs de la charte UASZ
COLOR_PRIMARY = colors.HexColor("#145C42")       # Vert forêt UASZ
COLOR_PRIMARY_LIGHT = colors.HexColor("#EBF5F0") # Vert d'eau très clair
COLOR_ACCENT = colors.HexColor("#C8754D")        # Ocre Casamance
COLOR_ACCENT_LIGHT = colors.HexColor("#FDF3EE")  # Ocre pastel
COLOR_DARK = colors.HexColor("#1E293B")          # Texte anthracite
COLOR_MUTED = colors.HexColor("#64748B")         # Gris légende
COLOR_BORDER = colors.HexColor("#CBD5E1")        # Bordures fines
COLOR_BG_LIGHT = colors.HexColor("#F8FAF9")      # Fond alterné

class AcademicNumberedCanvas(canvas.Canvas):
    """
    Gestionnaire de canevas ReportLab à deux passes :
    - Numérotation dynamique exacte : 'Page X / Y'
    - En-tête courant avec filet séparateur (masqué sur la couverture)
    - Pied de page académique avec rappel d'affiliation (UASZ / Licence Génie Logiciel)
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, total_pages):
        # Ne rien afficher sur la page de couverture
        if self._pageNumber == 1:
            return

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(COLOR_MUTED)

        # En-tête académique
        self.drawString(20*mm, 283*mm, "UASZ — Licence en Ingénierie Informatique (Génie Logiciel)")
        self.drawRightString(190*mm, 283*mm, "Mémoire de Projet Opérationnel")
        self.setStrokeColor(COLOR_BORDER)
        self.setLineWidth(0.5)
        self.line(20*mm, 280*mm, 190*mm, 280*mm)

        # Pied de page académique
        self.line(20*mm, 16*mm, 190*mm, 16*mm)
        self.drawString(20*mm, 12*mm, "Plateforme Touristique & Culturelle en Casamance (Flutter & Spring Boot)")
        page_str = f"Page {self._pageNumber} / {total_pages}"
        self.drawRightString(190*mm, 12*mm, page_str)

        self.restoreState()


def get_styles():
    base = getSampleStyleSheet()
    s = {}

    s['cover_univ'] = ParagraphStyle(
        'CoverUniv', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=15, leading=19,
        textColor=COLOR_PRIMARY, alignment=1, spaceAfter=6
    )
    s['cover_dept'] = ParagraphStyle(
        'CoverDept', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=10.5, leading=14,
        textColor=COLOR_DARK, alignment=1, spaceAfter=14
    )
    s['cover_type'] = ParagraphStyle(
        'CoverType', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=12, leading=15,
        textColor=COLOR_ACCENT, alignment=1, spaceAfter=8
    )
    s['cover_title'] = ParagraphStyle(
        'CoverTitle', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=13, leading=17,
        textColor=COLOR_PRIMARY, alignment=1, spaceAfter=14
    )
    s['cover_meta'] = ParagraphStyle(
        'CoverMeta', parent=base['Normal'],
        fontName='Helvetica', fontSize=9.5, leading=13.5,
        textColor=COLOR_DARK, alignment=0
    )
    s['cover_sub'] = ParagraphStyle(
        'CoverSub', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=10, leading=13,
        textColor=COLOR_PRIMARY, alignment=1
    )

    s['h1'] = ParagraphStyle(
        'AcadH1', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=13.5, leading=17,
        textColor=COLOR_PRIMARY, spaceBefore=10, spaceAfter=6, keepWithNext=True
    )
    s['h2'] = ParagraphStyle(
        'AcadH2', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=11, leading=14.5,
        textColor=COLOR_PRIMARY, spaceBefore=8, spaceAfter=4, keepWithNext=True
    )
    s['h3'] = ParagraphStyle(
        'AcadH3', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=9.5, leading=13,
        textColor=COLOR_ACCENT, spaceBefore=6, spaceAfter=3, keepWithNext=True
    )
    s['body'] = ParagraphStyle(
        'AcadBody', parent=base['Normal'],
        fontName='Helvetica', fontSize=9.2, leading=13.2,
        textColor=COLOR_DARK, alignment=4, spaceAfter=5
    )
    s['body_bold'] = ParagraphStyle(
        'AcadBodyBold', parent=s['body'],
        fontName='Helvetica-Bold'
    )
    s['bullet'] = ParagraphStyle(
        'AcadBullet', parent=s['body'],
        leftIndent=12, firstLineIndent=-8, spaceAfter=3
    )
    s['th'] = ParagraphStyle(
        'AcadTH', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=8, leading=10.5,
        textColor=colors.white, alignment=1
    )
    s['td'] = ParagraphStyle(
        'AcadTD', parent=base['Normal'],
        fontName='Helvetica', fontSize=8, leading=10.5,
        textColor=COLOR_DARK, alignment=0
    )
    s['td_center'] = ParagraphStyle(
        'AcadTDCenter', parent=s['td'], alignment=1
    )
    s['td_code'] = ParagraphStyle(
        'AcadTDCode', parent=s['td'],
        fontName='Courier', fontSize=7.5, leading=9.5
    )
    s['caption'] = ParagraphStyle(
        'AcadCaption', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=8.2, leading=11,
        textColor=COLOR_PRIMARY, alignment=1, spaceBefore=3, spaceAfter=6
    )
    s['code_block'] = ParagraphStyle(
        'AcadCode', parent=base['Normal'],
        fontName='Courier', fontSize=7.5, leading=9.5,
        textColor=colors.HexColor("#0F172A")
    )
    return s


def create_pdf_story(s, page_map=None):
    if page_map is None:
        page_map = {}

    def p_page(marker_key):
        return str(page_map.get(marker_key, '...'))

    story = []

    # =========================================================================
    # PAGE 1 : PAGE DE GARDE OFFICIELLE UASZ
    # =========================================================================
    story.append(Paragraph("UNIVERSITÉ ASSANE SECK DE ZIGUINCHOR", s['cover_univ']))
    story.append(Paragraph("<b>UFR DES SCIENCES ET TECHNOLOGIES</b><br/>"
                           "Département Informatique<br/>"
                           "Licence en Ingénierie Informatique (Génie Logiciel)", s['cover_dept']))

    logo_path = 'assets/images/logo_uasz.jpeg'
    if os.path.exists(logo_path):
        story.append(RLImage(logo_path, width=28*mm, height=28*mm))
        story.append(Spacer(1, 4))

    story.append(HRFlowable(width="100%", thickness=1.5, color=COLOR_PRIMARY, spaceBefore=4, spaceAfter=8))
    story.append(Paragraph("PROJET OPÉRATIONNEL DE FIN DE CYCLE", s['cover_type']))
    story.append(Paragraph(
        "« CONCEPTION ET IMPLÉMENTATION D’UNE APPLICATION MOBILE ET WEB DE DÉCOUVERTE ET DE RÉSERVATION DE VISITES TOURISTIQUES ET CULTURELLES EN CASAMANCE »",
        s['cover_title']
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_ACCENT, spaceBefore=2, spaceAfter=8))

    binome_table = Table([
        [
            Paragraph("<b>Présenté et soutenu par :</b><br/>"
                      "• <b>Collé SYLL</b> (Matricule : 202300489)<br/>"
                      "• <b>Ndeye Thiamba FAYE</b> (Matricule : 202300488)", s['cover_meta']),
            Paragraph("<b>Sous la direction de :</b><br/>"
                      "• <b>M. Lamine FATY</b><br/>"
                      "Enseignant-Chercheur<br/>"
                      "Département Informatique, UASZ", s['cover_meta'])
        ]
    ], colWidths=[85*mm, 85*mm])
    binome_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(binome_table)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Membres du jury d'évaluation :</b>", s['cover_sub']))
    story.append(Spacer(1, 2))

    jury_table = Table([
        [Paragraph("Prénom et Nom", s['th']), Paragraph("Grade", s['th']), Paragraph("Qualité", s['th']), Paragraph("Structure", s['th'])],
        [Paragraph("<b>Dr. ........................................</b>", s['td']), Paragraph("Maître de Conférences", s['td']), Paragraph("Président du Jury", s['td']), Paragraph("UASZ", s['td'])],
        [Paragraph("<b>M. Lamine FATY</b>", s['td']), Paragraph("Enseignant-Chercheur", s['td']), Paragraph("Encadrant / Rapporteur", s['td']), Paragraph("UASZ", s['td'])],
        [Paragraph("<b>Dr. ........................................</b>", s['td']), Paragraph("Enseignant-Chercheur", s['td']), Paragraph("Examinateur", s['td']), Paragraph("UASZ", s['td'])],
    ], colWidths=[55*mm, 42*mm, 43*mm, 30*mm])
    jury_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(jury_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Année universitaire : 2025 - 2026</b>", s['cover_sub']))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2 : REMERCIEMENTS
    # =========================================================================
    story.append(Paragraph("REMERCIEMENTS", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=12))

    story.append(Paragraph(
        "Au terme de ce projet opérationnel de Licence en Ingénierie Informatique à l'Université Assane Seck de Ziguinchor (UASZ), "
        "nous rendons grâce à Dieu Tout-Puissant de nous avoir accordé la santé, la force et la persévérance nécessaires pour mener ce travail à son terme.",
        s['body']
    ))
    story.append(Paragraph(
        "Nous adressons nos remerciements les plus chaleureux et notre profonde reconnaissance à nos familles respectives, en particulier à nos parents, "
        "pour leur amour, leurs sacrifices, leur soutien moral et financier indéfectible, ainsi que leurs encouragements tout au long de notre parcours universitaire.",
        s['body']
    ))
    story.append(Paragraph(
        "Nous remercions également notre encadrant, <b>Monsieur Lamine FATY</b>, Enseignant-Chercheur au Département Informatique de l'UASZ, "
        "pour sa disponibilité, ses orientations méthodologiques rigoureuses et ses conseils avisés tout au long de la réalisation de ce projet d'ingénierie logicielle, "
        "ainsi que l'ensemble du corps professoral du Département Informatique et de l'UFR Sciences et Technologies.",
        s['body']
    ))
    story.append(Paragraph(
        "Enfin, nous exprimons notre sincère gratitude à nos camarades de promotion, aux professionnels et guides touristiques locaux de Casamance qui ont enrichi nos investigations de terrain, "
        "et à toutes les personnes qui, de près ou de loin, ont contribué par leur soutien technique et humain à l'aboutissement de ce travail.",
        s['body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3 : RÉSUMÉ TECHNIQUE & ABSTRACT
    # =========================================================================
    story.append(Paragraph("RÉSUMÉ TECHNIQUE & ABSTRACT", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("<b>Résumé Technique (Français) :</b>", s['h2']))
    story.append(Paragraph(
        "<b>Contexte :</b> La Casamance possède un patrimoine culturel, historique et naturel d’une grande richesse, mais sa mise en valeur reste freinée "
        "par l’absence d’une vitrine numérique centralisée, l’instabilité de la connectivité mobile dans certaines zones insulaires et une gestion majoritairement manuelle des réservations et des encaissements.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Mission principale :</b> L’objectif de ce projet opérationnel est de concevoir et d’implémenter une application multiplateforme (Mobile Android et Web) "
        "dédiée à la découverte géolocalisée des sites touristiques casamançais, à la réservation de visites guidées, à la simulation de paiements mobiles (Wave et Orange Money), "
        "à l’émission de billets numériques infalsifiables par QR Code et au contrôle d’accès via un espace guide dédié.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Stack technique :</b> La solution repose sur une architecture 3-tiers découplée. La couche présentation est développée avec <b>Flutter (Dart)</b> selon les principes Material 3, "
        "en intégrant un mécanisme de persistance locale (<i>SharedPreferences</i>) assurant la consultation hors-ligne des sites et favoris. "
        "La couche métier s’appuie sur une API REST sans état développée avec <b>Spring Boot 3 (Java 21)</b>, intégrant le calcul géodésique de Haversine et la validation anti-rejeu des billets. "
        "Les données sont stockées dans <b>MySQL 8</b> sur le cloud managé <b>Aiven</b> via un tunnel chiffré SSL/TLS, et le backend est conteneurisé avec <b>Docker</b> puis déployé sur <b>Render</b> derrière un reverse-proxy Nginx.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Méthode de gestion de projet :</b> Le développement a été conduit selon la méthodologie Agile Scrum, structurée en sept sprints incrémentaux avec gestion d’un Product Backlog priorisé, "
        "planification des sprints, revues de code croisées sous Git et suivi régulier avec l’encadrant.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Mots-clés :</b> Génie Logiciel, Architecture 3-Tiers, Flutter, Spring Boot 3, MySQL 8, Mode Hors-Ligne, Billetterie QR Code, Formule de Haversine, Agile Scrum, Casamance, UASZ.",
        s['body_bold']
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Technical Abstract (English) :</b>", s['h2']))
    story.append(Paragraph(
        "<b>Context & Mission:</b> The Casamance region in southern Senegal is renowned for its rich cultural, historical, and ecological heritage. "
        "However, tourism promotion remains hindered by fragmented information, fluctuating cellular coverage in rural/island areas, and manual cash handling. "
        "This capstone project engineers a production-ready, cross-platform software solution (Android Mobile & Responsive Web) dedicated to the geo-located discovery, "
        "real-time reservation, mobile payment simulation (Wave & Orange Money), cryptographic QR code ticketing, and access audit for local tour guides.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Technical Architecture:</b> The system adheres to an industry-standard 3-Tier decoupled architecture. The presentation layer is built with Flutter/Dart (Material 3) "
        "featuring local persistence via <i>SharedPreferences</i> for full Offline-First resilience. The business layer comprises a stateless Spring Boot 3 / Java 21 REST API "
        "incorporating Haversine distance calculations and atomic anti-replay ticket validation. Data persistence is managed on an Aiven-hosted MySQL 8 cloud cluster over enforced SSL/TLS tunnels. "
        "Continuous deployment is orchestrated with Docker multi-stage containers on Render with Nginx SNI reverse-proxying.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Keywords:</b> Software Engineering, 3-Tier Architecture, Flutter, Spring Boot 3, MySQL 8, Offline-First, QR Code Ticketing, Haversine Formula, Agile Scrum, Cloud Deployment.",
        s['body_bold']
    ))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 4 : GLOSSAIRE ET SIGLES
    # =========================================================================
    story.append(Paragraph("GLOSSAIRE ET LISTE DES SIGLES", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))
    story.append(Paragraph(
        "Le tableau ci-dessous recense les principaux sigles et termes techniques de Génie Logiciel utilisés dans le présent rapport afin d’en faciliter la lecture :",
        s['body']
    ))

    glossary_data = [
        [Paragraph("Sigle / Terme", s['th']), Paragraph("Signification et Définition Opérationnelle", s['th'])],
        [Paragraph("<b>API</b>", s['td']), Paragraph("Application Programming Interface (Interface de programmation applicative REST HTTP).", s['td'])],
        [Paragraph("<b>BCrypt</b>", s['td']), Paragraph("Algorithme de hachage cryptographique adaptatif à sel utilisé pour sécuriser les mots de passe.", s['td'])],
        [Paragraph("<b>CRUD</b>", s['td']), Paragraph("Create, Read, Update, Delete (Opérations élémentaires de manipulation des données persistantes).", s['td'])],
        [Paragraph("<b>DAO</b>", s['td']), Paragraph("Data Access Object (Objet d’accès aux données isolant les requêtes relationnelles de la logique métier).", s['td'])],
        [Paragraph("<b>DTO</b>", s['td']), Paragraph("Data Transfer Object (Objet de transfert de données entre couches réseau pour protéger le modèle interne).", s['td'])],
        [Paragraph("<b>GL</b>", s['td']), Paragraph("Génie Logiciel (Ingénierie méthodique de conception, développement, test et maintenance logicielle).", s['td'])],
        [Paragraph("<b>IoC</b>", s['td']), Paragraph("Inversion of Control (Inversion de contrôle / Injection de dépendances via Spring Framework).", s['td'])],
        [Paragraph("<b>JPA</b>", s['td']), Paragraph("Jakarta Persistence API (Spécification de persistance objet-relationnelle sous Java avec Hibernate).", s['td'])],
        [Paragraph("<b>JSON</b>", s['td']), Paragraph("JavaScript Object Notation (Format léger et standard d’échange de données textuelles structurées).", s['td'])],
        [Paragraph("<b>Offline-First</b>", s['td']), Paragraph("Approche de conception garantissant la disponibilité et la consultation des données sans réseau actif.", s['td'])],
        [Paragraph("<b>QR Code</b>", s['td']), Paragraph("Quick Response Code (Code-barres bidimensionnel encodant un payload cryptographique infalsifiable).", s['td'])],
        [Paragraph("<b>RACI</b>", s['td']), Paragraph("Matrice des responsabilités : Responsible (Réalisateur), Accountable (Approbateur), Consulted, Informed.", s['td'])],
        [Paragraph("<b>REST</b>", s['td']), Paragraph("Representational State Transfer (Style d’architecture sans état pour services web distribués sur HTTP).", s['td'])],
        [Paragraph("<b>SNI</b>", s['td']), Paragraph("Server Name Indication (Extension TLS permettant l’identification sécurisée du nom d'hôte virtuel cible).", s['td'])],
        [Paragraph("<b>SSL / TLS</b>", s['td']), Paragraph("Secure Sockets Layer / Transport Layer Security (Protocoles de chiffrement réseau obligatoire sur Aiven).", s['td'])],
        [Paragraph("<b>UASZ</b>", s['td']), Paragraph("Université Assane Seck de Ziguinchor.", s['td'])],
        [Paragraph("<b>UML</b>", s['td']), Paragraph("Unified Modeling Language (Langage universel de modélisation orientée objet de l'OMG).", s['td'])],
        [Paragraph("<b>WCAG</b>", s['td']), Paragraph("Web Content Accessibility Guidelines (Normes internationales d’accessibilité et de contraste numérique).", s['td'])],
    ]

    t_gloss = Table(glossary_data, colWidths=[35*mm, 135*mm])
    t_gloss.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_gloss)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 5 : SOMMAIRE GÉNÉRAL & TABLES D'ILLUSTRATIONS
    # =========================================================================
    story.append(Paragraph("SOMMAIRE GÉNÉRAL", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    somm_rows = [
        [Paragraph("<b>REMERCIEMENTS</b>", s['body']), Paragraph(f"<b>{p_page('remerciements')}</b>", s['body'])],
        [Paragraph("<b>RÉSUMÉ TECHNIQUE & ABSTRACT</b>", s['body']), Paragraph(f"<b>{p_page('resume')}</b>", s['body'])],
        [Paragraph("<b>GLOSSAIRE ET LISTE DES SIGLES</b>", s['body']), Paragraph(f"<b>{p_page('glossaire')}</b>", s['body'])],
        [Paragraph("<b>SOMMAIRE GÉNÉRAL & TABLES DES ILLUSTRATIONS</b>", s['body']), Paragraph(f"<b>{p_page('sommaire')}</b>", s['body'])],
        [Paragraph("<b>INTRODUCTION GÉNÉRALE</b>", s['body']), Paragraph(f"<b>{p_page('intro')}</b>", s['body'])],
        [Paragraph("<b>CHAPITRE 1 : GESTION DE PROJET ET APPROCHE MÉTHODOLOGIQUE</b>", s['body']), Paragraph(f"<b>{p_page('chap1')}</b>", s['body'])],
        [Paragraph("&nbsp;&nbsp;1.1 Contexte technique du projet en Génie Logiciel", s['body']), Paragraph(p_page('chap1'), s['body'])],
        [Paragraph("&nbsp;&nbsp;1.2 Méthodologie Agile Scrum adoptée et rituels", s['body']), Paragraph(p_page('sec12'), s['body'])],
        [Paragraph("&nbsp;&nbsp;1.3 Qualité logicielle, métriques ISO/IEC 25010 et normes de codage", s['body']), Paragraph(p_page('sec13'), s['body'])],
        [Paragraph("&nbsp;&nbsp;1.4 Justification des choix technologiques et comparatifs", s['body']), Paragraph(p_page('sec14'), s['body'])],
        [Paragraph("&nbsp;&nbsp;1.5 Répartition des rôles et matrice des responsabilités (RACI)", s['body']), Paragraph(p_page('sec15'), s['body'])],
        [Paragraph("<b>CHAPITRE 2 : SPÉCIFICATION ET ANALYSE DES BESOINS (CAHIER DES CHARGES)</b>", s['body']), Paragraph(f"<b>{p_page('chap2')}</b>", s['body'])],
        [Paragraph("&nbsp;&nbsp;2.1 Recueil des besoins et étude d'opportunité terrain", s['body']), Paragraph(p_page('chap2'), s['body'])],
        [Paragraph("&nbsp;&nbsp;2.2 Identification des acteurs et User Stories Gherkin", s['body']), Paragraph(p_page('sec22'), s['body'])],
        [Paragraph("&nbsp;&nbsp;2.3 Spécification détaillée des besoins fonctionnels", s['body']), Paragraph(p_page('sec23'), s['body'])],
        [Paragraph("&nbsp;&nbsp;2.4 Spécification des exigences non fonctionnelles et contraintes", s['body']), Paragraph(p_page('sec24'), s['body'])],
        [Paragraph("&nbsp;&nbsp;2.5 Modélisation UML des besoins (Cas d'utilisation, Activités, Séquences, États)", s['body']), Paragraph(p_page('sec25'), s['body'])],
        [Paragraph("<b>CHAPITRE 3 : CONCEPTION DU SYSTÈME (GÉNIE LOGICIEL)</b>", s['body']), Paragraph(f"<b>{p_page('chap3')}</b>", s['body'])],
        [Paragraph("&nbsp;&nbsp;3.1 Architecture logicielle 3-Tiers découplée et déploiement cloud", s['body']), Paragraph(p_page('chap3'), s['body'])],
        [Paragraph("&nbsp;&nbsp;3.2 Diagramme de composants du système distribué", s['body']), Paragraph(p_page('sec32'), s['body'])],
        [Paragraph("&nbsp;&nbsp;3.3 Diagramme de packages et organisation modulaire", s['body']), Paragraph(p_page('sec33'), s['body'])],
        [Paragraph("&nbsp;&nbsp;3.4 Sécurisation du déploiement cloud (Render, Nginx SNI, Aiven SSL)", s['body']), Paragraph(p_page('sec34'), s['body'])],
        [Paragraph("&nbsp;&nbsp;3.5 Diagramme de classes métier orienté objet", s['body']), Paragraph(p_page('sec35'), s['body'])],
        [Paragraph("&nbsp;&nbsp;3.6 Diagramme d'objets (instanciation concrète lors d'une validation)", s['body']), Paragraph(p_page('sec36'), s['body'])],
        [Paragraph("&nbsp;&nbsp;3.7 Patrons de conception (Design Patterns) appliqués et justifiés", s['body']), Paragraph(p_page('sec37'), s['body'])],
        [Paragraph("<b>CHAPITRE 4 : IMPLÉMENTATION ET TESTS FONCTIONNELS</b>", s['body']), Paragraph(f"<b>{p_page('chap4')}</b>", s['body'])],
        [Paragraph("&nbsp;&nbsp;4.1 Outils et technologies d'ingénierie mobilisés", s['body']), Paragraph(p_page('chap4'), s['body'])],
        [Paragraph("&nbsp;&nbsp;4.2 Développement de la solution & Galeries d'écrans réels de l'application", s['body']), Paragraph(p_page('sec42'), s['body'])],
        [Paragraph("&nbsp;&nbsp;4.3 Description approfondie des algorithmes clés (Haversine & Anti-Rejeu)", s['body']), Paragraph(p_page('sec43'), s['body'])],
        [Paragraph("&nbsp;&nbsp;4.4 Gestion robuste des exceptions et résilience réseau", s['body']), Paragraph(p_page('sec44'), s['body'])],
        [Paragraph("&nbsp;&nbsp;4.5 Stratégie de tests unitaires, d'intégration et grille fonctionnelle T-01 à T-10", s['body']), Paragraph(p_page('sec45'), s['body'])],
        [Paragraph("<b>CONCLUSION GÉNÉRALE & PERSPECTIVES</b>", s['body']), Paragraph(f"<b>{p_page('conclusion')}</b>", s['body'])],
        [Paragraph("<b>BIBLIOGRAPHIE ET ANNEXES TECHNIQUES</b>", s['body']), Paragraph(f"<b>{p_page('biblio')}</b>", s['body'])],
    ]

    t_somm = Table(somm_rows, colWidths=[150*mm, 20*mm])
    t_somm.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 0.3, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 1.6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.6),
        ('ALIGN', (1,0), (1,-1), 'RIGHT'),
    ]))
    story.append(t_somm)
    story.append(Spacer(1, 10))

    story.append(Paragraph("LISTE DES FIGURES ET ILLUSTRATIONS", s['h2']))
    fig_rows = [
        [Paragraph("Figure 1.1 : Revue croisée de code sous GitHub et fusion de branche sans conflit", s['td']), Paragraph(f"Page {p_page('fig11')}", s['td_center'])],
        [Paragraph("Figure 2.1 : Diagramme UML global des Cas d'Utilisation du système", s['td']), Paragraph(f"Page {p_page('fig21')}", s['td_center'])],
        [Paragraph("Figure 2.2 : Diagramme d'Activités UML : Parcours de Réservation et Paiement Hybride", s['td']), Paragraph(f"Page {p_page('fig22')}", s['td_center'])],
        [Paragraph("Figure 2.3 : Diagramme de Séquence Système : Réservation et Délivrance du Billet QR", s['td']), Paragraph(f"Page {p_page('fig23')}", s['td_center'])],
        [Paragraph("Figure 2.4 : Diagramme de Séquence Système : Contrôle d'accès et scan QR Guide anti-rejeu", s['td']), Paragraph(f"Page {p_page('fig24')}", s['td_center'])],
        [Paragraph("Figure 2.5 : Diagramme d'États-Transitions du cycle de vie d'une réservation", s['td']), Paragraph(f"Page {p_page('fig25')}", s['td_center'])],
        [Paragraph("Figure 3.1 : Architecture logicielle 3-Tiers et déploiement cloud sécurisé (Render & Aiven)", s['td']), Paragraph(f"Page {p_page('fig31')}", s['td_center'])],
        [Paragraph("Figure 3.2 : Diagramme de composants du système distribué (Flutter Client & Spring API)", s['td']), Paragraph(f"Page {p_page('fig32')}", s['td_center'])],
        [Paragraph("Figure 3.4 : Diagramme de classes métier orienté objet (Modèle de Domaine)", s['td']), Paragraph(f"Page {p_page('fig34')}", s['td_center'])],
        [Paragraph("Figure 4.1 : Interface Mobile — Catalogue patrimonial et calcul géodésique de proximité", s['td']), Paragraph(f"Page {p_page('fig41')}", s['td_center'])],
        [Paragraph("Figure 4.2 : Interface Mobile — Fiche détaillée du site patrimonial (Île de Carabane)", s['td']), Paragraph(f"Page {p_page('fig42')}", s['td_center'])],
        [Paragraph("Figure 4.3 : Interface Mobile — Formulaire réactif de réservation (FormState) et paiement", s['td']), Paragraph(f"Page {p_page('fig43')}", s['td_center'])],
        [Paragraph("Figure 4.4 : Interface Mobile — Billetterie numérique et génération du QR Code sécurisé", s['td']), Paragraph(f"Page {p_page('fig44')}", s['td_center'])],
        [Paragraph("Figure 4.5 : Interface Mobile — Espace Guide officiel : contrôle d'accès et validation anti-rejeu", s['td']), Paragraph(f"Page {p_page('fig45')}", s['td_center'])],
        [Paragraph("Figure 4.6 : Interface Web Responsive — Vue d'ensemble sur grand écran (Desktop 1440px)", s['td']), Paragraph(f"Page {p_page('fig46')}", s['td_center'])],
    ]
    t_figs = Table(fig_rows, colWidths=[145*mm, 25*mm])
    t_figs.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_figs)
    story.append(PageBreak())

    # =========================================================================
    # INTRODUCTION GÉNÉRALE
    # =========================================================================
    story.append(Paragraph("INTRODUCTION GÉNÉRALE", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("1. Contexte du projet", s['h2']))
    story.append(Paragraph(
        "Située au sud du Sénégal, la région naturelle de Casamance bénéficie d’un patrimoine touristique exceptionnel, "
        "combinant sites historiques emblématiques tels que l’île de Carabane, lieux de mémoire coloniale et de résistance, sanctuaires traditionnels "
        "et espaces écotouristiques d’une biodiversité préservée (bolongs, mangroves et forêts classées). "
        "Cependant, le secteur touristique local demeure confronté à plusieurs freins structurels majeurs. "
        "L’information sur les circuits, les disponibilités et les tarifs officiels reste dispersée, les réservations s’effectuent encore majoritairement "
        "par téléphone ou directement sur place, et la couverture réseau mobile instable dans les zones rurales ou insulaires complique l’accès continu aux services numériques en situation de mobilité.",
        s['body']
    ))
    story.append(Paragraph(
        "Parallèlement, la généralisation fulgurante des smartphones et l’adoption massive des solutions de paiement mobile au Sénégal — notamment Wave et Orange Money — "
        "offrent une opportunité concrète de transformation digitale de la filière. "
        "Digitaliser la découverte, la réservation, le paiement et la validation des visites permet d’améliorer significativement l’expérience des visiteurs "
        "tout en dotant les guides locaux et les gestionnaires de sites d’un outil fiable de pointage, de traçabilité et d’audit financier.",
        s['body']
    ))

    story.append(Paragraph("2. Problématique technique en Génie Logiciel", s['h2']))
    story.append(Paragraph(
        "D’un point de vue de Génie Logiciel, la réalisation d’une telle plateforme soulève des défis d’ingénierie précis liés aux contraintes du terrain casamançais. "
        "La problématique centrale du projet peut être formulée ainsi :",
        s['body']
    ))
    story.append(Paragraph(
        "<i>« Comment concevoir et implémenter une architecture logicielle distribuée (Mobile et Web), hautement découplée et sécurisée, "
        "capable de garantir la continuité de consultation en mode déconnecté (Offline-First), d’assurer l’intégrité transactionnelle des billets numériques "
        "par QR Code cryptographique contre toute tentative de réutilisation frauduleuse, et de concilier de façon robuste les flux de paiement mobile électronique et le règlement en espèces au guichet ? »</i>",
        ParagraphStyle('Problematique', parent=s['body'], leftIndent=15, rightIndent=15, textColor=COLOR_PRIMARY, fontName='Helvetica-Oblique')
    ))

    story.append(Paragraph("3. Objectif du rapport", s['h2']))
    story.append(Paragraph(
        "L’objectif principal de ce rapport est de démontrer comment les principes fondamentaux, les méthodes et les patrons de conception du Génie Logiciel "
        "ont été appliqués de manière rigoureuse et professionnelle à chaque étape du cycle de vie du projet. "
        "Il s’agit notamment d’illustrer la conduite du projet selon la méthode Agile Scrum, le recueil structuré des besoins, "
        "leur modélisation formelle à travers les diagrammes UML (Cas d'utilisation, Activités, Séquence, États-Transitions, Classes et Composants), "
        "le choix et la justification d’une architecture 3-tiers découplée, ainsi que la mise en œuvre d'une stratégie d'assurance qualité "
        "combinant gestion typée des exceptions et tests automatisés.",
        s['body']
    ))

    story.append(Paragraph("4. Annonce du plan", s['h2']))
    story.append(Paragraph(
        "Afin de répondre méthodiquement à la problématique posée, ce mémoire est structuré en quatre chapitres complémentaires :",
        s['body']
    ))
    story.append(Paragraph("• <b>Chapitre 1 : Gestion de projet et approche méthodologique</b> présente l’environnement technique, l’organisation Agile Scrum, les métriques de qualité logicielle (norme ISO/IEC 25010), la justification des choix technologiques et la répartition équilibrée des tâches au sein du binôme (matrice RACI).", s['bullet']))
    story.append(Paragraph("• <b>Chapitre 2 : Spécification et Analyse des besoins (Cahier des charges)</b> formalise le recueil d’exigences sur le terrain, détaille les User Stories et leurs critères d’acceptation Gherkin, et développe la modélisation UML comportementale complète du système.", s['bullet']))
    story.append(Paragraph("• <b>Chapitre 3 : Conception du système (Génie Logiciel)</b> explicite l’architecture 3-tiers découplée, les diagrammes structurels de composants, de packages, de déploiement cloud sécurisé, le modèle de classes métier orienté objet et les patrons de conception (Design Patterns) appliqués.", s['bullet']))
    story.append(Paragraph("• <b>Chapitre 4 : Implémentation et tests fonctionnels</b> expose le développement modulaire de la solution, les galeries d'écrans réels, les algorithmes clés (formule géodésique de Haversine et contrôle anti-rejeu), la gestion des exceptions et la validation par les grilles de tests automatisés et fonctionnels.", s['bullet']))
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 1 : GESTION DE PROJET ET APPROCHE MÉTHODOLOGIQUE
    # =========================================================================
    story.append(Paragraph("CHAPITRE 1 : GESTION DE PROJET ET APPROCHE MÉTHODOLOGIQUE", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("1.1 Contexte technique du projet", s['h2']))
    story.append(Paragraph(
        "Dans un projet de Génie Logiciel destiné au terrain casamançais, le contexte technique impose trois exigences majeures dès la phase de cadrage :",
        s['body']
    ))
    story.append(Paragraph("1. <b>Hétérogénéité des terminaux :</b> La diversité du parc de smartphones des visiteurs (majoritairement Android de versions variées) et la nécessité pour les gestionnaires d'accéder à la plateforme depuis des postes fixes imposent une base de code multiplateforme unifiée.", s['bullet']))
    story.append(Paragraph("2. <b>Tolérance aux pannes et résilience réseau :</b> En raison des zones blanches ou des coupures intermittentes de connectivité sur les îles du fleuve ou les pistes rurales, l'application doit fonctionner en mode déconnecté (<i>Offline-First</i>) : les données des sites consultés et les billets réservés doivent rester lisibles hors-ligne.", s['bullet']))
    story.append(Paragraph("3. <b>Intégrité transactionnelle et anti-rejeu :</b> Le système doit garantir qu'un billet émis ne puisse en aucun cas être validé deux fois (prévention des fraudes à l'entrée) et maintenir une stricte cohérence entre les règlements mobiles préalables et les encaissements en espèces au guichet.", s['bullet']))

    story.append(Paragraph("1.2 Méthodologie Agile Scrum, rituels et gestion du backlog", s['h2']))
    story.append(Paragraph(
        "Pour répondre à ces contraintes tout en conservant une forte capacité d’adaptation aux retours de notre encadrant, nous avons adopté la méthodologie <b>Agile Scrum</b>. "
        "Le cycle de développement s’est articulé autour de <b>sept sprints incrémentaux d’une semaine chacun</b>, chaque sprint délivrant un incrément logiciel fonctionnel et testable :",
        s['body']
    ))
    story.append(Paragraph("• <b>Sprint 1 :</b> Cadrage, étude de faisabilité, initialisation du dépôt Git partagé et modélisation initiale UML.", s['bullet']))
    story.append(Paragraph("• <b>Sprint 2 :</b> Architecture 3-tiers, mise en place du backend Spring Boot 3 et connexion à la base MySQL 8.", s['bullet']))
    story.append(Paragraph("• <b>Sprint 3 :</b> Interface Flutter Material 3, implémentation du catalogue patrimonial et calcul de distance géodésique.", s['bullet']))
    story.append(Paragraph("• <b>Sprint 4 :</b> Moteur de réservation réactif (FormState), persistance locale hors-ligne via SharedPreferences.", s['bullet']))
    story.append(Paragraph("• <b>Sprint 5 :</b> Simulation des flux de paiement (Wave, Orange Money, Guichet) et génération des billets numériques QR Code.", s['bullet']))
    story.append(Paragraph("• <b>Sprint 6 :</b> Développement de l'Espace Guide officiel, validation anti-rejeu atomique et module d'audit de caisse.", s['bullet']))
    story.append(Paragraph("• <b>Sprint 7 :</b> Conteneurisation Docker, déploiement cloud (Render & Aiven), campagne de tests automatisés et recette finale.", s['bullet']))

    git_pr_path = 'assets/illustrations/git_pr_review.png'
    if os.path.exists(git_pr_path):
        story.append(Spacer(1, 4))
        story.append(RLImage(git_pr_path, width=135*mm, height=72*mm))
        story.append(Paragraph("Figure 1.1 : Revue croisée de code sous GitHub et validation des Pull Requests sans conflit", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph("1.3 Qualité exigée : couverture de tests, dette technique et normes de codage", s['h2']))
    story.append(Paragraph(
        "La qualité logicielle a été encadrée selon les critères de la norme <b>ISO/IEC 25010</b> (fiabilité, maintenabilité, sécurité, portabilité et utilisabilité) :",
        s['body']
    ))
    story.append(Paragraph("• <b>Typage strict et null-safety :</b> Activation obligatoire du mode <i>sound null safety</i> sous Dart 3 et typage rigoureux en Java 21, éliminant les erreurs d'exécution de type <i>NullPointerException</i>.", s['bullet']))
    story.append(Paragraph("• <b>Normes de nommage et propreté :</b> Respect scrupuleux des conventions Java CamelCase et Dart snake_case/PascalCase, respect des principes SOLID et application continue de la règle du Boy Scout.", s['bullet']))
    story.append(Paragraph("• <b>Analyse statique continue :</b> Exécution systématique de <code>flutter analyze</code> avant chaque commit, garantissant un score de <b>0 issue (0 warning, 0 error)</b>.", s['bullet']))
    story.append(Paragraph("• <b>Couverture de tests :</b> Approche combinée associant tests unitaires (JUnit 5 & Mockito pour la logique métier, calcul Haversine et anti-rejeu) et tests fonctionnels d'intégration sur émulateurs Android et navigateurs Web.", s['bullet']))

    story.append(Paragraph("1.4 Justification des choix technologiques", s['h2']))
    story.append(Paragraph(
        "Chaque brique technique a été sélectionnée à l’issue d’une analyse comparative rigoureuse fondée sur la performance, la maturité industrielle et la viabilité académique :",
        s['body']
    ))

    tech_table_data = [
        [Paragraph("Domaine", s['th']), Paragraph("Choix retenu", s['th']), Paragraph("Alternatives écartées", s['th']), Paragraph("Justification technique de Génie Logiciel", s['th'])],
        [
            Paragraph("<b>Frontend Mobile & Web</b>", s['td']),
            Paragraph("<b>Flutter 3 (Dart 3)</b>", s['td']),
            Paragraph("React Native, Ionic, Angular", s['td']),
            Paragraph("Base de code unique pour Android et Web, compilation native AOT très performante, typage fort et richesse de l'écosystème Material 3.", s['td'])
        ],
        [
            Paragraph("<b>Backend API REST</b>", s['td']),
            Paragraph("<b>Spring Boot 3 (Java 21)</b>", s['td']),
            Paragraph("Node.js (Express), Django, PHP", s['td']),
            Paragraph("Robustesse du typage statique, écosystème d'entreprise éprouvé, injection de dépendances native (IoC), Spring Data JPA et excellente maintenabilité.", s['td'])
        ],
        [
            Paragraph("<b>Base de données</b>", s['td']),
            Paragraph("<b>MySQL 8 (Aiven Cloud)</b>", s['td']),
            Paragraph("MongoDB, PostgreSQL", s['td']),
            Paragraph("Modèle relationnel strict indispensable pour l'intégrité référentielle des réservations et comptes, hébergement managé haute disponibilité avec SSL.", s['td'])
        ],
        [
            Paragraph("<b>Déploiement Cloud</b>", s['td']),
            Paragraph("<b>Docker + Render + Nginx</b>", s['td']),
            Paragraph("Hébergement VPS manuel", s['td']),
            Paragraph("Portabilité complète dev/prod via conteneurs Docker, intégration continue automatisée sur Git, terminaison TLS 1.3 et gestion SNI par reverse-proxy.", s['td'])
        ],
    ]
    t_tech = Table(tech_table_data, colWidths=[32*mm, 35*mm, 35*mm, 68*mm])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_tech)
    story.append(Spacer(1, 8))

    story.append(Paragraph("1.5 Répartition des rôles et matrice RACI", s['h2']))
    story.append(Paragraph(
        "Afin d’assurer une progression parallèle efficace tout en garantissant une maîtrise globale du système par les deux membres du binôme, "
        "les responsabilités ont été réparties selon la matrice RACI présentée ci-dessous (R : Réalisateur, A : Approbateur, C : Consulté, I : Informé) :",
        s['body']
    ))

    raci_data = [
        [Paragraph("Activité / Module du projet", s['th']), Paragraph("Collé SYLL", s['th']), Paragraph("Ndeye Thiamba FAYE", s['th']), Paragraph("Encadrant (M. FATY)", s['th'])],
        [Paragraph("Analyse des besoins et modélisation UML formelle", s['td']), Paragraph("<b>R</b> (Réalisateur)", s['td_center']), Paragraph("<b>R</b> (Réalisateur)", s['td_center']), Paragraph("<b>A / C</b>", s['td_center'])],
        [Paragraph("Architecture backend Spring Boot 3 & API REST JSON", s['td']), Paragraph("<b>R / A</b> (Lead)", s['td_center']), Paragraph("<b>C</b> (Consultée)", s['td_center']), Paragraph("<b>I</b>", s['td_center'])],
        [Paragraph("Modélisation SGBD MySQL 8 & Déploiement Cloud Docker/Render", s['td']), Paragraph("<b>R / A</b> (Lead)", s['td_center']), Paragraph("<b>C</b> (Consultée)", s['td_center']), Paragraph("<b>I</b>", s['td_center'])],
        [Paragraph("Interface UI/UX Flutter, Catalogue immersif & Calcul Haversine", s['td']), Paragraph("<b>C</b> (Consultée)", s['td_center']), Paragraph("<b>R / A</b> (Lead)", s['td_center']), Paragraph("<b>I</b>", s['td_center'])],
        [Paragraph("Module Réservation (FormState), Paiement & Billetterie QR", s['td']), Paragraph("<b>C</b> (Consultée)", s['td_center']), Paragraph("<b>R / A</b> (Lead)", s['td_center']), Paragraph("<b>I</b>", s['td_center'])],
        [Paragraph("Espace Guide officiel, validation anti-rejeu et rédaction du mémoire", s['td']), Paragraph("<b>R</b> (Réalisatrice)", s['td_center']), Paragraph("<b>R</b> (Réalisatrice)", s['td_center']), Paragraph("<b>A</b> (Approbateur)", s['td_center'])],
    ]
    t_raci = Table(raci_data, colWidths=[70*mm, 35*mm, 35*mm, 30*mm])
    t_raci.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_raci)
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 2 : SPÉCIFICATION ET ANALYSE DES BESOINS
    # =========================================================================
    story.append(Paragraph("CHAPITRE 2 : SPÉCIFICATION ET ANALYSE DES BESOINS", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("2.1 Recueil des besoins et étude d'opportunité terrain", s['h2']))
    story.append(Paragraph(
        "L’identification des besoins s’est appuyée sur une démarche empirique de terrain combinant plusieurs méthodes complémentaires : "
        "des entretiens semi-directifs menés auprès de guides accrédités à Ziguinchor, Oussouye et Carabane pour appréhender leurs méthodes d'accueil et de pointage, "
        "des questionnaires adressés à des touristes nationaux et internationaux pour cerner leurs attentes en matière de géolocalisation et de paiement mobile, "
        "ainsi que des sessions hebdomadaires d'arbitrage fonctionnel avec notre encadrant.",
        s['body']
    ))

    story.append(Paragraph("2.2 Acteurs, User Stories et critères d'acceptation Gherkin", s['h2']))
    story.append(Paragraph(
        "L’analyse du domaine fait ressortir trois acteurs principaux : le <b>Touriste</b> (qui découvre les circuits, réserve et présente son billet QR), "
        "le <b>Guide Touristique</b> (qui s'authentifie par PIN, valide les billets à l'entrée et contrôle la caisse) et l’<b>Administrateur</b> (qui supervise la plateforme). "
        "Les besoins ont été formalisés en huit User Stories (US-01 à US-08) selon le standard <i>Gherkin</i> (Étant donné / Quand / Alors) :",
        s['body']
    ))

    us_data = [
        [Paragraph("ID", s['th']), Paragraph("Acteur", s['th']), Paragraph("User Story", s['th']), Paragraph("Critères d'acceptation (Gherkin)", s['th'])],
        [Paragraph("<b>US-01</b>", s['td_code']), Paragraph("Touriste", s['td']), Paragraph("Consulter le catalogue géolocalisé trié par proximité.", s['td']), Paragraph("<b>Étant donné</b> la position GPS activée, <b>quand</b> le catalogue s'ouvre, <b>alors</b> chaque site affiche sa distance exacte en km calculée par Haversine.", s['td'])],
        [Paragraph("<b>US-02</b>", s['td_code']), Paragraph("Touriste", s['td']), Paragraph("Consulter les sites et favoris sans connexion Internet.", s['td']), Paragraph("<b>Étant donné</b> une absence de réseau 4G, <b>quand</b> l'utilisateur ouvre ses favoris, <b>alors</b> les données en cache local s'affichent instantanément.", s['td'])],
        [Paragraph("<b>US-03</b>", s['td_code']), Paragraph("Touriste", s['td']), Paragraph("Filtrer les circuits par catégorie patrimoniale.", s['td']), Paragraph("<b>Quand</b> un filtre (Historique, Culturel, Naturel) est sélectionné, <b>alors</b> la liste se met à jour immédiatement de façon réactive.", s['td'])],
        [Paragraph("<b>US-04</b>", s['td_code']), Paragraph("Touriste", s['td']), Paragraph("Réserver une visite via un formulaire réactif contrôlé.", s['td']), Paragraph("<b>Étant donné</b> des champs valides dans FormState, <b>quand</b> le formulaire est soumis, <b>alors</b> le montant total est calculé automatiquement.", s['td'])],
        [Paragraph("<b>US-05</b>", s['td_code']), Paragraph("Touriste", s['td']), Paragraph("Choisir un mode de règlement Wave, Orange Money ou Guichet.", s['td']), Paragraph("<b>Quand</b> le mode est validé, <b>alors</b> le statut de réservation passe à CONFIRMEE (mobile) ou EN_ATTENTE (guichet).", s['td'])],
        [Paragraph("<b>US-06</b>", s['td_code']), Paragraph("Touriste", s['td']), Paragraph("Obtenir un billet numérique haute densité avec QR Code unique.", s['td']), Paragraph("<b>Étant donné</b> une réservation confirmée, <b>quand</b> le billet est généré, <b>alors</b> le QR Code encode la référence unique et les métadonnées.", s['td'])],
        [Paragraph("<b>US-07</b>", s['td_code']), Paragraph("Guide", s['td']), Paragraph("Scanner ou saisir un billet dans l'Espace Guide pour le valider.", s['td']), Paragraph("<b>Étant donné</b> un billet valide, <b>quand</b> le guide le valide, <b>alors</b> son statut devient UTILISEE et tout second scan échoue (anti-rejeu).", s['td'])],
        [Paragraph("<b>US-08</b>", s['td_code']), Paragraph("Guide / Admin", s['td']), Paragraph("Consulter le journal des réservations et l'audit de caisse.", s['td']), Paragraph("<b>Quand</b> le tableau de bord guide s'ouvre, <b>alors</b> le total des entrées et le montant encaissé en caisse sont affichés.", s['td'])],
    ]
    t_us = Table(us_data, colWidths=[14*mm, 18*mm, 48*mm, 90*mm])
    t_us.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_us)
    story.append(Spacer(1, 8))

    story.append(Paragraph("2.3 Spécification des besoins fonctionnels", s['h2']))
    story.append(Paragraph(
        "Les besoins ont été articulés autour de six modules fonctionnels applicatifs majeurs (F1 à F6) :",
        s['body']
    ))

    func_data = [
        [Paragraph("Code", s['th']), Paragraph("Module Fonctionnel", s['th']), Paragraph("Description Détaillée du Service Logiciel", s['th'])],
        [Paragraph("<b>F1</b>", s['td_code']), Paragraph("Catalogue & Distance Haversine", s['td']), Paragraph("Affichage dynamique des fiches patrimoniales avec photos, coordonnées géodésiques, horaires, tarifs et tri automatique par proximité du visiteur.", s['td'])],
        [Paragraph("<b>F2</b>", s['td_code']), Paragraph("Gestionnaire Favoris Offline", s['td']), Paragraph("Sauvegarde et synchronisation locale persistante via SharedPreferences permettant une consultation complète des circuits sans connexion réseau.", s['td'])],
        [Paragraph("<b>F3</b>", s['td_code']), Paragraph("Moteur de Réservation Réactif", s['td']), Paragraph("Gestion du formulaire FormState, contrôle en direct des saisies (regex, dates futures), sélection du nombre de visiteurs et calcul en temps réel du coût.", s['td'])],
        [Paragraph("<b>F4</b>", s['td_code']), Paragraph("Passerelle de Paiement Hybride", s['td']), Paragraph("Prise en charge du règlement dématérialisé (simulation d'API marchande Wave / Orange Money) et du paiement différé en espèces au guichet physique.", s['td'])],
        [Paragraph("<b>F5</b>", s['td_code']), Paragraph("Billetterie & QR Code Crypté", s['td']), Paragraph("Génération automatique du billet numérique structuré, intégration d'un QR Code haute densité encodant la référence et disponible hors-ligne.", s['td'])],
        [Paragraph("<b>F6</b>", s['td_code']), Paragraph("Espace Guide & Audit de Caisse", s['td']), Paragraph("Interface sécurisée par code PIN (2026) pour la validation des arrivées par scan caméra ou saisie manuelle, contrôle anti-rejeu et audit financier.", s['td'])],
    ]
    t_func = Table(func_data, colWidths=[15*mm, 50*mm, 105*mm])
    t_func.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_func)
    story.append(Spacer(1, 8))

    story.append(Paragraph("2.4 Spécification des besoins non fonctionnels et contraintes", s['h2']))
    story.append(Paragraph("• <b>Performance :</b> Temps de réponse des endpoints REST inférieur à 200 ms sous charge nominale, interface fluide à 60 fps sous Flutter, affichage instantané du cache local dès le démarrage.", s['bullet']))
    story.append(Paragraph("• <b>Sécurité :</b> Chiffrement systématique des échanges réseau par SSL/TLS (HTTPS & JDBC Aiven), hachage adaptatif des mots de passe avec BCrypt et vérification stricte anti-rejeu côté serveur.", s['bullet']))
    story.append(Paragraph("• <b>Évolutivité :</b> Architecture REST sans état (stateless) facilitant le dimensionnement horizontal et l'intégration future des API marchandes officielles Wave/OM.", s['bullet']))
    story.append(Paragraph("• <b>Ergonomie & Accessibilité :</b> Respect scrupuleux des directives Material 3 et des ratios de contraste WCAG AA pour une lisibilité parfaite sous forte luminosité tropicale.", s['bullet']))
    story.append(PageBreak())

    # =========================================================================
    # 2.5 MODÉLISATION UML DES BESOINS
    # =========================================================================
    story.append(Paragraph("2.5 Modélisation UML des besoins (Vues Dynamiques & Comportementales)", s['h2']))
    story.append(Paragraph(
        "Afin de formaliser avec toute la rigueur du Génie Logiciel les interactions et les flux dynamiques du système, "
        "nous présentons ci-après les diagrammes UML élaborés selon la norme OMG :",
        s['body']
    ))

    # Figure 2.1 : Use Case
    uc_path = 'assets/illustrations/uml_use_case.png'
    if os.path.exists(uc_path):
        story.append(RLImage(uc_path, width=155*mm, height=105*mm))
        story.append(Paragraph("Figure 2.1 : Diagramme UML global des Cas d'Utilisation du système", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Analyse du Diagramme de Cas d'Utilisation :</b> Le diagramme structure les fonctionnalités autour des trois acteurs métier. "
        "On note l'usage de relations <i>«include»</i> fondamentales (le calcul de proximité Haversine est obligatoirement inclus lors de la consultation du catalogue, "
        "la validation réactive FormState est incluse dans la réservation, et le contrôle anti-rejeu est inclus dans la validation du billet). "
        "Les modalités de règlement (Wave, Orange Money, Guichet) et l'encaissement d'espèces constituent quant à elles des extensions <i>«extend»</i> bien isolées.",
        s['body']
    ))
    story.append(PageBreak())

    # Figure 2.2 : Diagramme d'Activités
    act_path = 'assets/illustrations/uml_activity_booking.png'
    if os.path.exists(act_path):
        story.append(RLImage(act_path, width=115*mm, height=150*mm))
        story.append(Paragraph("Figure 2.2 : Diagramme d'Activités UML — Parcours de Réservation et Paiement Hybride", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Analyse du Diagramme d'Activités :</b> Ce diagramme modélise le cycle d'aiguillage d'une réservation. "
        "En cas de saisie invalide, le contrôleur FormState bloque l'opération et invite à la correction. "
        "En cas de succès, le calcul du montant total s'exécute, puis le flux bifurque selon le mode choisi (paiement mobile instantané ou guichet). "
        "La barre de synchronisation (Join) garantit que quelle que soit l'option, le code unique de réservation CAS-RES-XXXX et le billet QR sont générés et placés en cache local.",
        s['body']
    ))
    story.append(PageBreak())

    # Figure 2.3 : Séquence Réservation
    seq_book_path = 'assets/illustrations/uml_sequence_booking.png'
    if os.path.exists(seq_book_path):
        story.append(RLImage(seq_book_path, width=158*mm, height=105*mm))
        story.append(Paragraph("Figure 2.3 : Diagramme de Séquence Système — Réservation et Délivrance du Billet QR", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Analyse de la Séquence de Réservation :</b> Le diagramme de séquence explicite le découplage asynchrone entre la vue Flutter, "
        "le service applicatif Dart, l'API REST Spring Boot et la persistance relationnelle MySQL Aiven. "
        "L'appel HTTP POST crée la réservation dans un état initial <i>EN_ATTENTE</i>, qui est immédiatement mis à jour à <i>CONFIRMEE</i> dès validation du paiement mobile. "
        "La dernière étape illustre la génération locale du QR Code cryptographique et sa mémorisation persistante dans <i>SharedPreferences</i>.",
        s['body']
    ))
    story.append(Spacer(1, 6))

    # Figure 2.4 : Séquence Validation Guide
    seq_val_path = 'assets/illustrations/uml_sequence_validation.png'
    if os.path.exists(seq_val_path):
        story.append(RLImage(seq_val_path, width=158*mm, height=100*mm))
        story.append(Paragraph("Figure 2.4 : Diagramme de Séquence Système — Contrôle d'Accès et Validation Anti-Rejeu", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Analyse du Contrôle Anti-Rejeu :</b> Cette modélisation formalise le cœur de sécurité de la billetterie. "
        "Dans le fragment alternatif (alt), si le billet scanné possède déjà le statut <i>UTILISEE</i>, le serveur lève immédiatement l'exception métier "
        "<code>ReservationAlreadyUsedException</code> renvoyant un code HTTP 409 Conflict qui déclenche une alerte visuelle rouge sur le terminal du guide. "
        "Dans le cas nominal, la mise à jour atomique bascule le statut vers <i>UTILISEE</i> avec horodatage strict et incrémente la caisse.",
        s['body']
    ))
    story.append(PageBreak())

    # Figure 2.5 : États-Transitions
    state_path = 'assets/illustrations/uml_state_machine.png'
    if os.path.exists(state_path):
        story.append(RLImage(state_path, width=145*mm, height=92*mm))
        story.append(Paragraph("Figure 2.5 : Diagramme d'États-Transitions du Cycle de Vie d'une Réservation", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Analyse du Cycle de Vie :</b> Une entité Réservation parcourt un graphe d'états fini et déterministe. "
        "L'état initial mène à <i>EN_ATTENTE</i> (création avec paiement guichet) ou directement à <i>CONFIRMEE</i> (si réglée par mobile money). "
        "L'état <i>CONFIRMEE</i> bascule de manière irréversible vers <i>UTILISEE</i> dès que le guide officiel procède au contrôle sur site. "
        "L'état puits <i>ANNULEE</i> capture les révocations préalables, garantissant qu'aucune transition ne puisse réactiver un billet annulé.",
        s['body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 3 : CONCEPTION DU SYSTÈME
    # =========================================================================
    story.append(Paragraph("CHAPITRE 3 : CONCEPTION DU SYSTÈME (GÉNIE LOGICIEL)", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("3.1 Architecture logicielle 3-Tiers et déploiement Cloud", s['h2']))
    story.append(Paragraph(
        "Conformément aux exigences de découplage et d’évolutivité du Génie Logiciel, le système repose sur une architecture 3-tiers distribuée : "
        "le <b>Tiers Présentation</b> (application cliente Flutter multiplateforme Android/Web gérant l'affichage Material 3 et le cache hors-ligne), "
        "le <b>Tiers Métier</b> (serveur d'applications Spring Boot 3 sous Java 21 exposant des endpoints REST JSON et appliquant les règles de gestion transactionnelles) "
        "et le <b>Tiers Données</b> (cluster MySQL 8 hébergé dans le cloud Aiven avec chiffrement matériel SSL/TLS) :",
        s['body']
    ))

    # Figure 3.1 : Déploiement 3-Tiers
    dep_path = 'assets/illustrations/uml_architecture_3tiers.png'
    if os.path.exists(dep_path):
        story.append(RLImage(dep_path, width=158*mm, height=110*mm))
        story.append(Paragraph("Figure 3.1 : Architecture Logicielle 3-Tiers et Déploiement Cloud Sécurisé (Render & Aiven)", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph("3.2 Diagramme de composants du système distribué", s['h2']))
    story.append(Paragraph(
        "Le diagramme de composants illustre l'indépendance et les interfaces de communication entre les sous-systèmes logiciels :",
        s['body']
    ))

    # Figure 3.2 : Composants
    cmp_path = 'assets/illustrations/uml_components.png'
    if os.path.exists(cmp_path):
        story.append(RLImage(cmp_path, width=158*mm, height=95*mm))
        story.append(Paragraph("Figure 3.2 : Diagramme de Composants du Système Distribué (Client Flutter & API Spring Boot)", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "Côté client, les modules spécialisés (<i>CatalogComponent</i>, <i>BookingComponent</i>, <i>GuideComponent</i>) "
        "s'appuient sur un gestionnaire de cache local <i>LocalCacheManager</i> et consomment l'API REST via le protocole HTTPS. "
        "Côté backend, les requêtes traversent la couche des contrôleurs (@RestController), sont déléguées aux services métier transactionnels (@Service) "
        "qui exploitent Spring Data JPA pour interroger le SGBD MySQL, tandis qu'un intercepteur global (@ControllerAdvice) centralise le traitement des anomalies.",
        s['body']
    ))
    story.append(PageBreak())

    story.append(Paragraph("3.3 Diagramme de packages et modularité", s['h2']))
    story.append(Paragraph(
        "Afin de garantir une lisibilité et une maintenabilité optimales du code source, l’organisation suit un découpage par fonctionnalité métier côté frontend et par couche architecturale côté backend :",
        s['body']
    ))

    pkg_table_data = [
        [Paragraph("Couche", s['th']), Paragraph("Organisation des Packages", s['th']), Paragraph("Responsabilité et Rôle Architectural", s['th'])],
        [
            Paragraph("<b>Frontend Flutter</b>", s['td']),
            Paragraph("<b>lib/core/</b><br/>(config, models, theme, utils, widgets)", s['td_code']),
            Paragraph("Configuration générale de l'API (ApiConfig), modèles de données immuables, thème global Material 3, utilitaire géodésique Haversine et composants réutilisables.", s['td'])
        ],
        [
            Paragraph("<b>Frontend Flutter</b>", s['td']),
            Paragraph("<b>lib/features_colle/</b><br/>(auth, catalogue, details, reviews)", s['td_code']),
            Paragraph("Gestion de session utilisateur/guide, catalogue des sites immersifs, calcul de proximité en direct, fiches descriptives détaillées et avis vérifiés.", s['td'])
        ],
        [
            Paragraph("<b>Frontend Flutter</b>", s['td']),
            Paragraph("<b>lib/features_thiamba/</b><br/>(reservation, payment, ticketing, guide)", s['td_code']),
            Paragraph("Moteur de réservation réactif FormState, simulation de paiement mobile Wave/OM, affichage sécurisé du billet QR Code et dashboard officiel du guide.", s['td'])
        ],
        [
            Paragraph("<b>Backend Spring Boot</b>", s['td']),
            Paragraph("<b>com.casamance.tourisme</b><br/>(controllers, services, entities, repositories, dto, exceptions)", s['td_code']),
            Paragraph("Architecture en couches découplées : contrôleurs REST sécurisés, logique métier transactionnelle, entités JPA avec contraintes d'intégrité, interfaces de persistance et gestion centralisée des exceptions.", s['td'])
        ],
    ]
    t_pkg = Table(pkg_table_data, colWidths=[32*mm, 52*mm, 86*mm])
    t_pkg.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_pkg)
    story.append(Spacer(1, 8))

    story.append(Paragraph("3.4 Sécurisation du déploiement cloud (Render, Nginx SNI, Aiven SSL)", s['h2']))
    story.append(Paragraph(
        "En production cloud, le déploiement a exigé une configuration réseau industrielle. "
        "Les requêtes clients HTTPS arrivent sur l'infrastructure Render, où un reverse-proxy Nginx Alpine assure la terminaison TLS 1.3 avec activation explicite de la directive "
        "<code>proxy_ssl_server_name on</code> (SNI), indispensable pour résoudre l'adresse virtuelle du conteneur Spring Boot 3 sans rupture de certificat. "
        "Le conteneur Spring Boot (empaqueté en image légère JRE 21 Alpine) établit une liaison JDBC sécurisée sur le port chiffré 11504 vers le cluster MySQL Aiven.",
        s['body']
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("3.5 Diagramme de classes métier orienté objet", s['h2']))
    story.append(Paragraph(
        "Le modèle de domaine conceptuel capture les cinq entités fondamentales du système et leurs associations :",
        s['body']
    ))

    # Figure 3.4 : Classes
    cls_path = 'assets/illustrations/uml_class_diagram.png'
    if os.path.exists(cls_path):
        story.append(RLImage(cls_path, width=158*mm, height=110*mm))
        story.append(Paragraph("Figure 3.4 : Diagramme de Classes Métier Orienté Objet (Modèle de Domaine)", s['caption']))
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Analyse du Modèle de Classes :</b> L'entité <code>SitePatrimonial</code> encapsule ses coordonnées géodésiques et son tarif unitaire. "
        "Une <code>Reservation</code> relie un <code>Utilisateur</code> à un site pour une date, un effectif et un montant total calculé. "
        "Elle intègre un code unique cryptographique et gère les énumérations <code>StatutReservation</code> (EN_ATTENTE, CONFIRMEE, UTILISEE, ANNULEE) "
        "et <code>ModePaiement</code> (WAVE, ORANGE_MONEY, GUICHET_ESPECES).",
        s['body']
    ))
    story.append(PageBreak())

    story.append(Paragraph("3.6 Diagramme d'objets (instanciation concrète)", s['h2']))
    story.append(Paragraph(
        "Pour valider l'exactitude des multiplicités et des types, un scénario d'instanciation à l'exécution a été modélisé : "
        "la validation sur le terrain d'une visite à l'Île de Carabane. "
        "Le système matérialise simultanément en mémoire l'instance <code>siteCarabane : SitePatrimonial</code> (id=1, nom='Île de Carabane', prix=5000 FCFA), "
        "l'instance <code>touriste01 : Utilisateur</code> (nom='Moussa DIOP', telephone='+221771234567'), "
        "l'instance <code>res042 : Reservation</code> (code='CAS-RES-2026-042', effectif=2, montantTotal=10000 FCFA, statut=UTILISEE) "
        "et l'instance <code>guide01 : Utilisateur</code> (nom='Lamine FATY', role=GUIDE) ayant opéré le pointage d'accès.",
        s['body']
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("3.7 Patrons de conception (Design Patterns) appliqués et justifiés", s['h2']))
    story.append(Paragraph(
        "L'ingénierie du code source s'appuie sur six patrons de conception majeurs issus des catalogues GoF et d'architecture d'entreprise :",
        s['body']
    ))

    pat_table_data = [
        [Paragraph("Patron de Conception", s['th']), Paragraph("Famille / Catégorie", s['th']), Paragraph("Application Concrète dans le Projet et Justification de Génie Logiciel", s['th'])],
        [
            Paragraph("<b>Singleton</b>", s['td']),
            Paragraph("Création (GoF)", s['td']),
            Paragraph("Centralisation du client HTTP Dio/Http et de la configuration réseau Flutter (ApiConfig) dans une instance unique, évitant les fuites mémoire et la multiplication des sockets de connexion.", s['td'])
        ],
        [
            Paragraph("<b>Factory Method</b>", s['td']),
            Paragraph("Création (GoF)", s['td']),
            Paragraph("Méthodes usines statiques <code>fromJson()</code> et <code>toJson()</code> sur les modèles Dart et DTOs Java, découplant l'instanciation typée de la désérialisation textuelle JSON.", s['td'])
        ],
        [
            Paragraph("<b>Observer / Reactive State</b>", s['td']),
            Paragraph("Comportement (GoF)", s['td']),
            Paragraph("Surveillance réactive de l'état des formulaires de réservation (FormState) et propagation instantanée des notifications d'ajout aux favoris sur l'ensemble des vues de l'application.", s['td'])
        ],
        [
            Paragraph("<b>Data Transfer Object (DTO)</b>", s['td']),
            Paragraph("Architecture Entreprise", s['td']),
            Paragraph("Objets de transfert (ReservationDto, ValidationDto) isolant hermétiquement les entités JPA internes des contrats d'interface exposés sur le web, protégeant le schéma relationnel contre la sur-exposition.", s['td'])
        ],
        [
            Paragraph("<b>Repository</b>", s['td']),
            Paragraph("Architecture Entreprise", s['td']),
            Paragraph("Interfaces Spring Data JPA (ReservationRepository, SiteRepository) abstrayant totalement les opérations SQL derrière des méthodes orientées collections et requêtes dérivées.", s['td'])
        ],
        [
            Paragraph("<b>Injection de Dépendances (IoC)</b>", s['td']),
            Paragraph("Architecture Spring", s['td']),
            Paragraph("Injection systématique par constructeur des services et des repositories dans les contrôleurs Spring Boot, garantissant un couplage faible et permettant l'injection de bouchons (mocks) lors des tests unitaires.", s['td'])
        ],
    ]
    t_pat = Table(pat_table_data, colWidths=[38*mm, 32*mm, 100*mm])
    t_pat.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_pat)
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 4 : IMPLÉMENTATION ET TESTS FONCTIONNELS
    # =========================================================================
    story.append(Paragraph("CHAPITRE 4 : IMPLÉMENTATION ET TESTS FONCTIONNELS", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("4.1 Outils et technologies d'ingénierie mobilisés", s['h2']))
    story.append(Paragraph(
        "L’environnement d’ingénierie a réuni des technologies conformes aux normes professionnelles de l'industrie logicielle : "
        "SDK Flutter 3.22+ et Dart 3 avec l’EDI Visual Studio Code pour le frontend ; "
        "Spring Boot 3.2.5 avec Java 21 OpenJDK LTS et Apache Maven sous IntelliJ IDEA pour le backend ; "
        "SGBD relationnel MySQL 8 managé dans le cloud Aiven avec chiffrement SSL/TLS ; "
        "moteurs Docker Engine et Nginx Alpine pour la conteneurisation ; "
        "Postman pour les bancs d'essais d'API et Git/GitHub pour la gestion de versions collaborative.",
        s['body']
    ))

    story.append(Paragraph("4.2 Galeries d'écrans réels de l'application (Mobile & Responsive Web)", s['h2']))
    story.append(Paragraph(
        "Les figures ci-dessous illustrent le comportement effectif des parcours utilisateurs développés au sein de la solution :",
        s['body']
    ))

    # Planche 1 : Mobile Home & Site Details
    ui_home = 'assets/illustrations/ui_home_mobile.png'
    ui_details = 'assets/illustrations/ui_site_details.png'
    if os.path.exists(ui_home) and os.path.exists(ui_details):
        t_ui1 = Table([
            [RLImage(ui_home, width=75*mm, height=135*mm), RLImage(ui_details, width=75*mm, height=135*mm)],
            [Paragraph("Figure 4.1 : Catalogue mobile et calcul Haversine", s['caption']),
             Paragraph("Figure 4.2 : Fiche détaillée du site patrimonial", s['caption'])]
        ], colWidths=[85*mm, 85*mm])
        t_ui1.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('TOPPADDING', (0,0), (-1,-1), 1),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ]))
        story.append(t_ui1)

    story.append(PageBreak())

    # Planche 2 : Mobile Booking Form & QR Ticket
    ui_book = 'assets/illustrations/ui_booking_form.png'
    ui_ticket = 'assets/illustrations/ui_qr_ticket.png'
    if os.path.exists(ui_book) and os.path.exists(ui_ticket):
        t_ui2 = Table([
            [RLImage(ui_book, width=75*mm, height=135*mm), RLImage(ui_ticket, width=75*mm, height=135*mm)],
            [Paragraph("Figure 4.3 : Formulaire réactif FormState et paiement", s['caption']),
             Paragraph("Figure 4.4 : Billetterie avec QR Code infalsifiable", s['caption'])]
        ], colWidths=[85*mm, 85*mm])
        t_ui2.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('TOPPADDING', (0,0), (-1,-1), 1),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ]))
        story.append(t_ui2)

    story.append(PageBreak())

    # Planche 3 : Guide Dashboard & Web Desktop
    ui_guide = 'assets/illustrations/ui_guide_dashboard.png'
    ui_web = 'assets/illustrations/ui_desktop_responsive.png'
    if os.path.exists(ui_guide):
        t_guide = Table([
            [
                RLImage(ui_guide, width=75*mm, height=135*mm),
                Paragraph(
                    "<b>Description de l'Espace Guide officiel :</b><br/><br/>"
                    "L'interface guide a été spécifiquement conçue pour répondre aux contraintes des agents d'accueil sur les sites patrimoniaux :<br/><br/>"
                    "• <b>Authentification sécurisée par PIN (2026) :</b> Déverrouille instantanément la session d'audit sans alourdir le parcours sur le terrain.<br/><br/>"
                    "• <b>Module de validation double-canal :</b> Permet au guide de scanner le QR Code directement via l'objectif caméra ou de taper manuellement la référence alphanumérique (CAS-RES-XXXX).<br/><br/>"
                    "• <b>Contrôle anti-rejeu en temps réel :</b> Tout billet scanné une seconde fois déclenche un retour sonore et une alerte rouge bloquante (rejet HTTP 409 Conflict).<br/><br/>"
                    "• <b>Audit de caisse journalier :</b> Comptabilisation automatique des effectifs validés et des encaissements perçus en espèces au guichet.",
                    s['body']
                )
            ],
            [Paragraph("Figure 4.5 : Espace Guide officiel et validation anti-rejeu", s['caption']), Paragraph("", s['caption'])]
        ], colWidths=[80*mm, 90*mm])
        t_guide.setStyle(TableStyle([
            ('ALIGN', (0,0), (0,0), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(t_guide)
        story.append(Spacer(1, 6))

    if os.path.exists(ui_web):
        story.append(RLImage(ui_web, width=155*mm, height=72*mm))
        story.append(Paragraph("Figure 4.6 : Interface Web Responsive — Affichage panoramique sur grand écran (Desktop 1440px)", s['caption']))

    story.append(PageBreak())

    # =========================================================================
    # 4.3 DESCRIPTION DES ALGORITHMES CLÉS
    # =========================================================================
    story.append(Paragraph("4.3 Description approfondie des algorithmes clés", s['h2']))
    story.append(Paragraph(
        "<b>1. Calcul géodésique de distance par la formule de Haversine :</b><br/>"
        "Afin de trier en temps réel les circuits patrimoniaux selon leur proximité exacte autour du visiteur "
        "sur une sphère terrestre de rayon moyen R = 6 371 km, le système implémente l'algorithme de Haversine "
        "à partir des coordonnées GPS (latitude et longitude en radians) :",
        s['body']
    ))

    haversine_box = Table([[
        Paragraph(
            "<b>Algorithme : Calcul de distance géodésique de Haversine</b><br/>"
            "<b>Entrées :</b> lat1, lon1 (utilisateur) ; lat2, lon2 (site patrimonial) en degrés décimaux ; R = 6371.0 km<br/>"
            "<b>1.</b> Convertir les écarts en radians : dLat = rad(lat2 - lat1) et dLon = rad(lon2 - lon1)<br/>"
            "<b>2.</b> Calcul de la corde orthodromique : a = sin²(dLat / 2) + cos(rad(lat1)) * cos(rad(lat2)) * sin²(dLon / 2)<br/>"
            "<b>3.</b> Calcul de l'angle central : c = 2 * atan2(sqrt(a), sqrt(1 - a))<br/>"
            "<b>4.</b> Distance finale : D = R * c<br/>"
            "<b>Complexité algorithmique :</b> Temporelle O(1), Spatiale O(1). Exécution en moins de 0.05 ms par site sous Dart.",
            s['code_block']
        )
    ]], colWidths=[170*mm])
    haversine_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), COLOR_BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, COLOR_PRIMARY),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(haversine_box)
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>2. Encodage cryptographique du QR Code et contrôle transactionnel anti-rejeu :</b><br/>"
        "Lors de la création d'une réservation confirmée, le serveur Spring Boot génère une référence unique "
        "suivant le formalisme <code>CAS-RES-{AAAA}-{HASH}</code>. Cette clé est encapsulée dans le payload du QR Code. "
        "Lors du passage au poste de contrôle, le serveur exécute une transaction atomique avec verrouillage :",
        s['body']
    ))

    antireplay_box = Table([[
        Paragraph(
            "<b>Algorithme : Validation transactionnelle et contrôle anti-rejeu</b><br/>"
            "<b>Entrée :</b> codeReservation (transmis par scan QR ou saisie guide)<br/>"
            "<b>1.</b> Recherche en base : res = reservationRepository.findByCode(codeReservation)<br/>"
            "<b>2. Si</b> res est absent : <b>Lever</b> ResourceNotFoundException (Code HTTP 404)<br/>"
            "<b>3. Si</b> res.getStatut() == StatutReservation.UTILISEE :<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>Lever</b> ReservationAlreadyUsedException('Billet déjà validé - Rejet anti-rejeu') [Code HTTP 409]<br/>"
            "<b>4. Si</b> res.getStatut() == StatutReservation.CONFIRMEE ou EN_ATTENTE (avec encaissement) :<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;res.setStatut(StatutReservation.UTILISEE)<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;res.setDateValidation(LocalDateTime.now())<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;reservationRepository.save(res)<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>Retourner</b> ValidationDto(status='SUCCESS', visiteur=res.getNom(), effectif=res.getNbPersonnes()) [HTTP 200]",
            s['code_block']
        )
    ]], colWidths=[170*mm])
    antireplay_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), COLOR_BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, COLOR_PRIMARY),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(antireplay_box)
    story.append(Spacer(1, 8))

    story.append(Paragraph("4.4 Gestion des exceptions et résilience réseau", s['h2']))
    story.append(Paragraph(
        "Une attention particulière a été portée à la tolérance aux fautes réseau et logicielles :",
        s['body']
    ))
    story.append(Paragraph("• <b>Côté client Flutter :</b> Tout appel réseau est encapsulé dans des blocs try/catch typés interceptant explicitement <code>SocketException</code> (perte de connectivité) et <code>TimeoutException</code> (délai dépassé). En cas d'échec, l'interface bascule de manière imperceptible sur les données mémorisées dans <i>SharedPreferences</i>.", s['bullet']))
    story.append(Paragraph("• <b>Côté backend Spring Boot :</b> Un gestionnaire global annoté <code>@RestControllerAdvice</code> intercepte toutes les exceptions personnalisées (<i>ResourceNotFoundException</i>, <i>ReservationAlreadyUsedException</i>) ainsi que les violations de contraintes Jakarta (@Valid), traduisant chaque anomalie en un DTO JSON structuré avec code HTTP idoine sans fuite de trace mémoire.", s['bullet']))
    story.append(Spacer(1, 6))

    story.append(Paragraph("4.5 Stratégie de tests et grille de validation fonctionnelle", s['h2']))
    story.append(Paragraph(
        "La recette de la plateforme a combiné tests automatisés JUnit 5 / Flutter Test et une grille de dix tests fonctionnels de bout en bout :",
        s['body']
    ))

    test_data = [
        [Paragraph("Réf.", s['th']), Paragraph("Scénario Testé", s['th']), Paragraph("Procédure et Données de Test", s['th']), Paragraph("Résultat Attendu", s['th']), Paragraph("Statut", s['th'])],
        [Paragraph("<b>T-01</b>", s['td_code']), Paragraph("Catalogue & Haversine", s['td']), Paragraph("Chargement catalogue avec position GPS Ziguinchor.", s['td']), Paragraph("Sites triés par proximité exacte avec distance en km.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-02</b>", s['td_code']), Paragraph("Filtrage catégoriel", s['td']), Paragraph("Sélection du filtre 'Historique' (Carabane).", s['td']), Paragraph("Mise à jour réactive immédiate sans rechargement.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-03</b>", s['td_code']), Paragraph("Mode Hors-Ligne", s['td']), Paragraph("Passage en mode avion et consultation des favoris.", s['td']), Paragraph("Données restituées fidèlement depuis SharedPreferences.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-04</b>", s['td_code']), Paragraph("Contrôle FormState", s['td']), Paragraph("Validation formulaire avec effectif vide ou 0.", s['td']), Paragraph("Blocage de l'émission et affichage des messages d'erreur.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-05</b>", s['td_code']), Paragraph("Paiement Wave/OM", s['td']), Paragraph("Simulation paiement mobile sur réservation 2 pers.", s['td']), Paragraph("Création en base avec statut immédiat CONFIRMEE.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-06</b>", s['td_code']), Paragraph("Paiement Guichet", s['td']), Paragraph("Sélection du règlement différé en espèces.", s['td']), Paragraph("Création avec statut EN_ATTENTE et calcul du dû.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-07</b>", s['td_code']), Paragraph("Billetterie QR Code", s['td']), Paragraph("Génération du billet sur écran TicketQRScreen.", s['td']), Paragraph("QR Code net, lisible et consultable hors-ligne.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-08</b>", s['td_code']), Paragraph("Validation Guide nominale", s['td']), Paragraph("Scan premier d'un billet valide dans l'Espace Guide.", s['td']), Paragraph("Passage au statut UTILISEE et incrément de la caisse.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-09</b>", s['td_code']), Paragraph("Contrôle anti-rejeu", s['td']), Paragraph("Tentative de second scan sur le même billet validé.", s['td']), Paragraph("Rejet HTTP 409 Conflict et alerte sonore/visuelle rouge.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
        [Paragraph("<b>T-10</b>", s['td_code']), Paragraph("Résilience coupure", s['td']), Paragraph("Arrêt momentané du serveur REST lors d'un appel.", s['td']), Paragraph("Capture TimeoutException sans crash applicatif.", s['td']), Paragraph("<font color='#16A34A'><b>Validé</b></font>", s['td_center'])],
    ]
    t_tests = Table(test_data, colWidths=[12*mm, 35*mm, 53*mm, 55*mm, 15*mm])
    t_tests.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, COLOR_BG_LIGHT]),
    ]))
    story.append(t_tests)
    story.append(PageBreak())

    # =========================================================================
    # CONCLUSION GÉNÉRALE & PERSPECTIVES
    # =========================================================================
    story.append(Paragraph("CONCLUSION GÉNÉRALE & PERSPECTIVES", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("1. Bilan du projet opérationnel", s['h2']))
    story.append(Paragraph(
        "Ce projet opérationnel d'ingénierie logicielle a permis de concevoir, d’implémenter et de déployer avec succès dans un environnement cloud fonctionnel "
        "une plateforme multiplateforme complète (Mobile Android et Responsive Web) dédiée à la valorisation touristique et culturelle de la Casamance. "
        "Au-delà de la livraison d’une solution concrète — intégrant le calcul de proximité par Haversine, la résilience hors-ligne (Offline-First), "
        "la billetterie numérique par QR Code sécurisé et l’espace guide officiel — ce travail a constitué une mise en œuvre intégrale "
        "des compétences du Génie Logiciel : pilotage Agile Scrum, modélisation formelle UML 2.5, architecture 3-tiers découplée, "
        "patrons de conception GoF, typage rigoureux Dart/Java, conteneurisation Docker et validation par tests automatisés.",
        s['body']
    ))

    story.append(Paragraph("2. Difficultés techniques rencontrées et solutions apportées", s['h2']))
    story.append(Paragraph(
        "La réalisation du projet a été jalonnée de plusieurs défis techniques stimulants que nous avons résolus avec rigueur :",
        s['body']
    ))
    story.append(Paragraph("• <b>Synchronisation du cache Offline :</b> La gestion de la cohérence entre les données persistantes locales dans <i>SharedPreferences</i> et la base relationnelle distante MySQL lors des transitions de connectivité intermittentes a nécessité la mise en œuvre d'un verrou logique et de statuts déterministes.", s['bullet']))
    story.append(Paragraph("• <b>Adaptation responsive unifiée :</b> L'ajustement dynamique de l'interface Flutter entre smartphones à écran étroit et navigateurs Web grand écran (Desktop 1440px) a exigé l'usage de layouts flexibles et de points de rupture adaptatifs (<i>MediaQuery</i>).", s['bullet']))
    story.append(Paragraph("• <b>Déploiement Cloud et négociation TLS/SNI :</b> La communication entre le reverse-proxy Nginx sur Render et le backend Spring Boot a initialement rencontré des rejets de certificats, résolus avec succès par l'activation de la directive <code>proxy_ssl_server_name on</code> et le paramétrage sécurisé du pool de connexions SSL vers Aiven.", s['bullet']))

    story.append(Paragraph("3. Perspectives d'évolution", s['h2']))
    story.append(Paragraph(
        "À l'issue de cette phase académique, plusieurs axes prometteurs permettront d'étendre la solution vers une échelle commerciale :",
        s['body']
    ))
    story.append(Paragraph("• <b>Intégration des API marchandes officielles :</b> Remplacer la simulation de paiement par le branchement direct des webhooks marchands Wave et Orange Money avec signatures cryptographiques HMAC.", s['bullet']))
    story.append(Paragraph("• <b>Audioguide patrimonial multilingue :</b> Intégrer un lecteur audio géolocalisé proposant les récits historiques en langues locales (Diola, Mandingue, Wolof) ainsi qu'en Français et Anglais pour les touristes étrangers.", s['bullet']))
    story.append(Paragraph("• <b>Moteur de recommandation personnalisé par IA :</b> Analyser les préférences des visiteurs pour suggérer des circuits touristiques sur-mesure combinant écotourisme, gastronomie et artisanat casamançais.", s['bullet']))
    story.append(PageBreak())

    # =========================================================================
    # BIBLIOGRAPHIE ET ANNEXES
    # =========================================================================
    story.append(Paragraph("BIBLIOGRAPHIE ET ANNEXES TECHNIQUES", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceAfter=8))

    story.append(Paragraph("Bibliographie et Références Normatives", s['h2']))
    story.append(Paragraph("1. <b>Sommerville, I.</b> (2016). <i>Software Engineering</i> (10th ed.). Pearson Education.", s['body']))
    story.append(Paragraph("2. <b>Pressman, R. S., & Maxim, B. R.</b> (2020). <i>Software Engineering: A Practitioner’s Approach</i> (9th ed.). McGraw-Hill.", s['body']))
    story.append(Paragraph("3. <b>Martin, R. C.</b> (2008). <i>Clean Code: A Handbook of Agile Software Craftsmanship</i>. Prentice Hall.", s['body']))
    story.append(Paragraph("4. <b>Gamma, E., Helm, R., Johnson, R., & Vlissides, J.</b> (1994). <i>Design Patterns: Elements of Reusable Object-Oriented Software</i>. Addison-Wesley.", s['body']))
    story.append(Paragraph("5. <b>Norme ISO/IEC 25010</b> : <i>Systèmes et génie du logiciel — Exigences de qualité et évaluation des systèmes et du logiciel (SQuaRE)</i>.", s['body']))
    story.append(Paragraph("6. <b>Norme ISO/IEC/IEEE 29119</b> : <i>Ingénierie du logiciel et des systèmes — Essais du logiciel</i>.", s['body']))
    story.append(Paragraph("7. <b>Documentation officielle Flutter & Dart</b> : https://docs.flutter.dev (Consultée en 2026).", s['body']))
    story.append(Paragraph("8. <b>Documentation officielle Spring Boot 3</b> : https://spring.io/projects/spring-boot (Consultée en 2026).", s['body']))
    story.append(Paragraph("9. <b>Documentation officielle MySQL 8 & Aiven Cloud</b> : https://dev.mysql.com & https://aiven.io/docs.", s['body']))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Annexe A : Synthèse du déploiement continu Cloud (Render & Aiven)", s['h2']))
    story.append(Paragraph(
        "L'API REST Spring Boot 3 est empaquetée via un <code>Dockerfile</code> multi-étapes optimisé : une première étape sous JDK 21 OpenJDK compile le projet avec Maven, "
        "puis extrait l'artefact JAR exécutable dans une image minimale JRE 21 Alpine ne pesant que 180 Mo. "
        "Toutes les variables sensibles (identifiants Aiven, mot de passe MySQL, certificats SSL, clés secrètes) sont injectées dynamiquement via le tableau de bord Render "
        "sans jamais figurer en clair dans le dépôt Git public, garantissant la conformité avec le principe <i>The Twelve-Factor App</i>.",
        s['body']
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Annexe B : Extrait du contrôleur Java — Validation atomique anti-rejeu", s['h2']))
    code_snippet = (
        "@PostMapping(\"/api/guide/validate/{code}\")\n"
        "public ResponseEntity<ValidationDto> validateTicket(@PathVariable String code) {\n"
        "    Reservation res = reservationRepository.findByCode(code)\n"
        "        .orElseThrow(() -> new ResourceNotFoundException(\"Billet introuvable : \" + code));\n"
        "    \n"
        "    // Contrôle d'accès et verrouillage anti-rejeu atomique\n"
        "    if (res.getStatut() == StatutReservation.UTILISEE) {\n"
        "        throw new ReservationAlreadyUsedException(\"Billet déjà validé le \" \n"
        "            + res.getDateValidation() + \" (Rejet anti-rejeu)\");\n"
        "    }\n"
        "    \n"
        "    res.setStatut(StatutReservation.UTILISEE);\n"
        "    res.setDateValidation(LocalDateTime.now());\n"
        "    reservationRepository.save(res);\n"
        "    return ResponseEntity.ok(ValidationDto.from(res));\n"
        "}"
    )
    t_code = Table([[Paragraph(code_snippet.replace('\n', '<br/>').replace(' ', '&nbsp;'), s['code_block'])]], colWidths=[170*mm])
    t_code.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), COLOR_BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, COLOR_PRIMARY),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_code)

    return story


def generate_exact_pdf(output_pdf_path):
    s = get_styles()

    # Passe 1 : détection des numéros de pages exacts
    doc_pass1 = SimpleDocTemplate(
        "temp_pass1.pdf",
        pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm,
    )
    story1 = create_pdf_story(s)
    doc_pass1.build(story1, canvasmaker=AcademicNumberedCanvas)

    reader = pypdf.PdfReader("temp_pass1.pdf")
    page_map = {}
    markers = {
        'remerciements': 'REMERCIEMENTS',
        'resume': 'RÉSUMÉ TECHNIQUE',
        'glossaire': 'GLOSSAIRE ET LISTE DES SIGLES',
        'sommaire': 'SOMMAIRE GÉNÉRAL',
        'intro': 'INTRODUCTION GÉNÉRALE',
        'chap1': 'CHAPITRE 1 : GESTION DE PROJET',
        'sec12': '1.2 Méthodologie Agile Scrum',
        'sec13': '1.3 Qualité exigée',
        'sec14': '1.4 Justification des choix',
        'sec15': '1.5 Répartition des rôles',
        'fig11': 'Figure 1.1',
        'chap2': 'CHAPITRE 2 : SPÉCIFICATION ET ANALYSE',
        'sec22': '2.2 Acteurs, User Stories',
        'sec23': '2.3 Spécification des besoins fonctionnels',
        'sec24': '2.4 Spécification des besoins non fonctionnels',
        'sec25': '2.5 Modélisation UML des besoins',
        'fig21': 'Figure 2.1',
        'fig22': 'Figure 2.2',
        'fig23': 'Figure 2.3',
        'fig24': 'Figure 2.4',
        'fig25': 'Figure 2.5',
        'chap3': 'CHAPITRE 3 : CONCEPTION DU SYSTÈME',
        'fig31': 'Figure 3.1',
        'sec32': '3.2 Diagramme de composants',
        'fig32': 'Figure 3.2',
        'sec33': '3.3 Diagramme de packages',
        'sec34': '3.4 Sécurisation du déploiement',
        'sec35': '3.5 Diagramme de classes',
        'fig34': 'Figure 3.4',
        'sec36': '3.6 Diagramme d\'objets',
        'sec37': '3.7 Patrons de conception',
        'chap4': 'CHAPITRE 4 : IMPLÉMENTATION ET TESTS',
        'sec42': '4.2 Galeries d\'écrans',
        'fig41': 'Figure 4.1',
        'fig42': 'Figure 4.2',
        'fig43': 'Figure 4.3',
        'fig44': 'Figure 4.4',
        'fig45': 'Figure 4.5',
        'fig46': 'Figure 4.6',
        'sec43': '4.3 Description approfondie',
        'sec44': '4.4 Gestion des exceptions',
        'sec45': '4.5 Stratégie de tests',
        'conclusion': 'CONCLUSION GÉNÉRALE',
        'biblio': 'BIBLIOGRAPHIE ET ANNEXES',
    }

    for idx, page in enumerate(reader.pages):
        text = page.extract_text()
        if idx < 6:
            for key in ['remerciements', 'resume', 'glossaire', 'sommaire']:
                if key not in page_map and markers[key] in text:
                    page_map[key] = idx + 1
        else:
            for key, query in markers.items():
                if key not in ['remerciements', 'resume', 'glossaire', 'sommaire']:
                    if key not in page_map and query in text:
                        page_map[key] = idx + 1

    for k in markers:
        if k not in page_map:
            page_map[k] = 1

    if os.path.exists("temp_pass1.pdf"):
        os.remove("temp_pass1.pdf")

    # Passe 2 : construction définitive avec les bons numéros de pages
    doc_final = SimpleDocTemplate(
        output_pdf_path,
        pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm,
    )
    final_story = create_pdf_story(s, page_map)
    doc_final.build(final_story, canvasmaker=AcademicNumberedCanvas)
    print(f"[OK] PDF mémoire complet généré ({len(pypdf.PdfReader(output_pdf_path).pages)} pages) : {output_pdf_path}")


def generate_matching_docx(output_docx_path):
    doc = docx.Document()
    
    # Marges 2 cm
    for section in doc.sections:
        section.top_margin = DocxInches(0.8)
        section.bottom_margin = DocxInches(0.8)
        section.left_margin = DocxInches(0.8)
        section.right_margin = DocxInches(0.8)

    # Style titre principal
    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_u = p_univ.add_run("UNIVERSITÉ ASSANE SECK DE ZIGUINCHOR\n")
    r_u.font.bold = True
    r_u.font.size = DocxPt(15)
    r_u.font.color.rgb = DocxRGBColor(0x14, 0x5C, 0x42)

    logo_path = 'assets/images/logo_uasz.jpeg'
    if os.path.exists(logo_path):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.add_run().add_picture(logo_path, width=DocxInches(1.2))

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.add_run("UFR DES SCIENCES ET TECHNOLOGIES\nDépartement Informatique\nLicence en Ingénierie Informatique (Génie Logiciel)\n").font.bold = True

    p_doc = doc.add_paragraph()
    p_doc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_doc = p_doc.add_run("MÉMOIRE DE FIN DE CYCLE — PROJET OPÉRATIONNEL\n")
    r_doc.font.bold = True
    r_doc.font.size = DocxPt(13)
    r_doc.font.color.rgb = DocxRGBColor(0xC8, 0x75, 0x4D)

    p_theme = doc.add_paragraph()
    p_theme.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_th = p_theme.add_run("« CONCEPTION ET IMPLÉMENTATION D’UNE APPLICATION MOBILE ET WEB DE DÉCOUVERTE ET DE RÉSERVATION DE VISITES TOURISTIQUES ET CULTURELLES EN CASAMANCE »\n")
    r_th.font.bold = True
    r_th.font.size = DocxPt(13.5)
    r_th.font.color.rgb = DocxRGBColor(0x14, 0x5C, 0x42)

    t_bin = doc.add_table(rows=1, cols=2)
    t_bin.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_bin.rows[0].cells[0].paragraphs[0].add_run(
        "Présenté et soutenu par :\n"
        "• Collé SYLL (Matricule : 202300489)\n"
        "• Ndeye Thiamba FAYE (Matricule : 202300488)"
    ).font.bold = True
    t_bin.rows[0].cells[1].paragraphs[0].add_run(
        "Sous la direction de :\n"
        "• M. Lamine FATY\n"
        "Enseignant-Chercheur\n"
        "Département Informatique, UASZ"
    ).font.bold = True

    doc.add_paragraph("\nMembres du jury d'évaluation :").runs[0].font.bold = True
    t_j = doc.add_table(rows=4, cols=4)
    t_j.style = 'Table Grid'
    headers = ["Prénom et nom", "Grade", "Qualité", "Structure"]
    for i, h in enumerate(headers):
        t_j.rows[0].cells[i].paragraphs[0].add_run(h).font.bold = True
    
    jury_content = [
        ["Dr. ........................................", "Maître de Conférences", "Président du Jury", "UASZ"],
        ["M. Lamine FATY", "Enseignant-Chercheur", "Encadrant / Rapporteur", "UASZ"],
        ["Dr. ........................................", "Enseignant-Chercheur", "Examinateur", "UASZ"],
    ]
    for r_idx, row in enumerate(jury_content):
        for c_idx, val in enumerate(row):
            t_j.rows[r_idx+1].cells[c_idx].paragraphs[0].add_run(val)

    p_an = doc.add_paragraph("\nAnnée universitaire : 2025 - 2026")
    p_an.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_an.runs[0].font.bold = True

    doc.add_page_break()

    # Remerciements
    doc.add_heading("REMERCIEMENTS", level=1)
    doc.add_paragraph("Au terme de ce projet opérationnel de Licence en Ingénierie Informatique à l'Université Assane Seck de Ziguinchor (UASZ), nous rendons grâce à Dieu Tout-Puissant pour la santé, la force et la persévérance accordées.")
    doc.add_paragraph("Nous adressons nos remerciements les plus chaleureux et notre profonde reconnaissance à nos familles respectives, en particulier à nos parents, pour leur amour, leurs sacrifices, leur soutien moral et financier indéfectible.")
    doc.add_paragraph("Nous exprimons notre profonde et sincère gratitude à notre encadrant, Monsieur Lamine FATY, Enseignant-Chercheur au Département Informatique de l'UASZ, pour sa disponibilité, sa rigueur scientifique et son accompagnement bienveillant tout au long de ce projet.")
    doc.add_paragraph("Nos remerciements s'adressent également aux autorités académiques de l'UASZ, à l'UFR Sciences et Technologies, au corps professoral et administratif, aux acteurs touristiques casamançais et à tous nos camarades de promotion.")

    doc.add_page_break()

    # Résumé
    doc.add_heading("RÉSUMÉ TECHNIQUE & ABSTRACT", level=1)
    doc.add_heading("Résumé Technique (Français)", level=2)
    doc.add_paragraph("Ce projet opérationnel porte sur la conception et l'implémentation d'une plateforme logicielle intégrée, multiplateforme (Mobile Android & Responsive Web), dédiée à la découverte géolocalisée et à la réservation de visites touristiques en Casamance. La solution repose sur une architecture 3-tiers découplée associant Flutter (Dart), Spring Boot 3 (Java 21) et MySQL 8 hébergé dans le cloud Aiven avec chiffrement SSL. Le déploiement continu est assuré par Docker sur Render derrière un reverse-proxy Nginx avec SNI. L'application intègre le calcul de distance de Haversine, un formulaire réactif FormState, des paiements simulés Wave/Orange Money, une billetterie QR Code sécurisée et un espace guide dédié avec validation instantanée anti-rejeu.")
    doc.add_paragraph("Mots-clés : Génie Logiciel, Architecture 3-Tiers, Flutter, Spring Boot 3, MySQL 8, Mode Hors-Ligne, Billetterie QR Code, Formule de Haversine, Agile Scrum, Casamance.")

    doc.add_heading("Technical Abstract (English)", level=2)
    doc.add_paragraph("This capstone project focuses on the engineering and implementation of an integrated cross-platform mobile and web application dedicated to the digital discovery and booking of cultural tours in Casamance. The system implements a modern 3-Tier architecture: Flutter/Dart for responsive UI and offline resilience (SharedPreferences), Spring Boot 3 and Java 21 for stateless RESTful APIs, and an Aiven-managed MySQL 8 cloud database over enforced SSL tunnels. Delivered features comprise an interactive catalog with Haversine distance calculations, a robust booking engine, mobile money workflows, dynamic tamper-proof QR code tickets, and a dedicated Tour Guide Dashboard with anti-replay validation.")
    doc.add_paragraph("Keywords : Software Engineering, 3-Tier Architecture, Flutter, Spring Boot, RESTful API, Offline-First Architecture, QR Code Ticketing, Mobile Money, Cultural Heritage, Casamance.")

    doc.add_page_break()

    # Glossaire
    doc.add_heading("GLOSSAIRE ET SIGLES", level=1)
    t_g = doc.add_table(rows=1, cols=2)
    t_g.style = 'Table Grid'
    t_g.rows[0].cells[0].paragraphs[0].add_run("Sigle / Terme").font.bold = True
    t_g.rows[0].cells[1].paragraphs[0].add_run("Signification et Définition").font.bold = True
    
    sigles = [
        ("API", "Application Programming Interface (Interface REST HTTP)"),
        ("BCrypt", "Algorithme de hachage cryptographique pour mots de passe"),
        ("CRUD", "Create, Read, Update, Delete"),
        ("DAO / DTO", "Data Access Object / Data Transfer Object"),
        ("IoC", "Inversion of Control (Injection de dépendances Spring)"),
        ("JPA", "Jakarta Persistence API (Hibernate ORM)"),
        ("Offline-First", "Conception garantissant le fonctionnement sans connexion active"),
        ("QR Code", "Quick Response Code bidimensionnel sécurisé"),
        ("RACI", "Matrice des responsabilités (Responsible, Accountable, Consulted, Informed)"),
        ("REST", "Representational State Transfer (Architecture web sans état)"),
        ("SNI / TLS", "Server Name Indication / Transport Layer Security (Chiffrement SSL)"),
        ("UASZ", "Université Assane Seck de Ziguinchor"),
        ("UML", "Unified Modeling Language (OMG)"),
        ("WCAG", "Web Content Accessibility Guidelines (Normes d'accessibilité)")
    ]
    for s_name, s_def in sigles:
        row = t_g.add_row()
        row.cells[0].paragraphs[0].add_run(s_name).font.bold = True
        row.cells[1].paragraphs[0].add_run(s_def)

    doc.add_page_break()

    # Introduction
    doc.add_heading("INTRODUCTION GÉNÉRALE", level=1)
    doc.add_heading("1. Contexte du projet", level=2)
    doc.add_paragraph("Située au sud du Sénégal, la région naturelle de Casamance bénéficie d’un patrimoine touristique exceptionnel combinant sites historiques (Île de Carabane), espaces écotouristiques et sanctuaires culturels. Cependant, le secteur touristique local demeure freiné par la dispersion des informations, l'instabilité de la connectivité dans les îles et la prédominance des encaissements manuels en espèces. La généralisation des smartphones et des paiements mobiles (Wave, Orange Money) offre l'opportunité d'une transformation digitale majeure.")
    doc.add_heading("2. Problématique technique", level=2)
    doc.add_paragraph("Comment concevoir et implémenter une architecture logicielle distribuée (Mobile et Web), découplée et sécurisée, capable d’assurer la continuité de service en mode déconnecté (Offline-First), de garantir l’infalsifiabilité des billets numériques par QR Code contre toute réutilisation frauduleuse et de concilier de façon robuste les flux de paiement mobile et au guichet ?")
    doc.add_heading("3. Objectif du rapport", level=2)
    doc.add_paragraph("Démontrer l'application méthodique des bonnes pratiques du Génie Logiciel : conduite de projet Agile Scrum, modélisation formelle UML 2.5, architecture 3-tiers découplée, patrons de conception GoF, typage rigoureux Dart 3 / Java 21 et validation par bancs d'essais automatisés.")

    doc.add_page_break()

    # Chapitre 1
    doc.add_heading("CHAPITRE 1 : GESTION DE PROJET ET APPROCHE MÉTHODOLOGIQUE", level=1)
    doc.add_heading("1.1 Contexte technique du projet", level=2)
    doc.add_paragraph("Contraintes majeures : hétérogénéité des terminaux (Android et Web), tolérance aux pannes réseau en milieu insulaire et intégrité transactionnelle anti-rejeu.")
    doc.add_heading("1.2 Méthodologie Agile Scrum", level=2)
    doc.add_paragraph("Organisation en sept sprints incrémentaux d'une semaine. Utilisation de GitHub pour la gestion du code source, la revue de code croisée et la validation sans conflit des Pull Requests.")
    
    if os.path.exists('assets/illustrations/git_pr_review.png'):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture('assets/illustrations/git_pr_review.png', width=DocxInches(5.5))
        p_cap = doc.add_paragraph("Figure 1.1 : Revue croisée de code sous GitHub et fusion sans conflit")
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.runs[0].font.size = DocxPt(9)
        p_cap.runs[0].font.italic = True

    doc.add_heading("1.3 Qualité logicielle et métriques ISO/IEC 25010", level=2)
    doc.add_paragraph("Activation du mode sound null safety sous Dart, respect strict des conventions Java/Spring, exécution systématique de flutter analyze (0 issue) et règle du Boy Scout.")
    doc.add_heading("1.4 Justification des choix technologiques", level=2)
    doc.add_paragraph("Flutter (base unique compilée native), Spring Boot 3 (robustesse, IoC et JPA), MySQL 8 sur Aiven Cloud (intégrité relationnelle et SSL), Docker & Render (automatisation CI/CD).")
    doc.add_heading("1.5 Répartition des rôles (Matrice RACI)", level=2)
    doc.add_paragraph("Collé SYLL (Direction architecturale, Backend Spring Boot, API REST, MySQL, Docker/Render/Aiven) et Ndeye Thiamba FAYE (UI/UX Mobile, Réservation FormState, Billetterie QR, Favoris hors-ligne, Espace Guide).")

    doc.add_page_break()

    # Chapitre 2
    doc.add_heading("CHAPITRE 2 : SPÉCIFICATION ET ANALYSE DES BESOINS", level=1)
    doc.add_heading("2.1 Recueil des besoins", level=2)
    doc.add_paragraph("Entretiens de terrain menés auprès de guides accrédités à Ziguinchor et Carabane, enquêtes auprès des visiteurs et réunions hebdomadaires d'arbitrage.")
    doc.add_heading("2.2 Acteurs et User Stories Gherkin", level=2)
    doc.add_paragraph("Acteurs : Touriste, Guide Touristique, Administrateur. 8 User Stories formalisées (US-01 à US-08) avec critères d'acceptation précis.")
    doc.add_heading("2.3 Modélisation UML des besoins", level=2)

    def add_docx_fig(path, title, width=5.5):
        if os.path.exists(path):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(path, width=DocxInches(width))
            pc = doc.add_paragraph(title)
            pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.runs[0].font.size = DocxPt(9)
            pc.runs[0].font.bold = True
            pc.runs[0].font.color.rgb = DocxRGBColor(0x14, 0x5C, 0x42)

    add_docx_fig('assets/illustrations/uml_use_case.png', "Figure 2.1 : Diagramme UML global des Cas d'Utilisation du système")
    add_docx_fig('assets/illustrations/uml_activity_booking.png', "Figure 2.2 : Diagramme d'Activités UML — Processus de Réservation et Paiement", width=4.5)
    add_docx_fig('assets/illustrations/uml_sequence_booking.png', "Figure 2.3 : Diagramme de Séquence Système — Réservation et Délivrance du Billet QR")
    add_docx_fig('assets/illustrations/uml_sequence_validation.png', "Figure 2.4 : Diagramme de Séquence Système — Contrôle d'Accès Guide et Anti-Rejeu")
    add_docx_fig('assets/illustrations/uml_state_machine.png', "Figure 2.5 : Diagramme d'États-Transitions du cycle de vie d'une réservation")

    doc.add_page_break()

    # Chapitre 3
    doc.add_heading("CHAPITRE 3 : CONCEPTION DU SYSTÈME (GÉNIE LOGICIEL)", level=1)
    doc.add_heading("3.1 Architecture logicielle 3-Tiers et déploiement cloud", level=2)
    doc.add_paragraph("Découplage strict entre Présentation (Flutter), Métier (Spring Boot 3) et Données (MySQL 8 Aiven SSL).")
    add_docx_fig('assets/illustrations/uml_architecture_3tiers.png', "Figure 3.1 : Architecture Logicielle 3-Tiers et Déploiement Cloud Sécurisé")
    add_docx_fig('assets/illustrations/uml_components.png', "Figure 3.2 : Diagramme de Composants du Système Distribué")
    add_docx_fig('assets/illustrations/uml_class_diagram.png', "Figure 3.4 : Diagramme de Classes Métier Orienté Objet (Modèle de Domaine)")

    doc.add_heading("3.7 Patrons de conception (Design Patterns)", level=2)
    doc.add_paragraph("Application de 6 patrons : Singleton (connexion HTTP), Factory Method (fromJson), Observer (FormState réactif), DTO (isolation réseau), Repository (Spring Data JPA) et Injection de Dépendances (Spring IoC).")

    doc.add_page_break()

    # Chapitre 4
    doc.add_heading("CHAPITRE 4 : IMPLÉMENTATION ET TESTS FONCTIONNELS", level=1)
    doc.add_heading("4.1 Outils et technologies", level=2)
    doc.add_paragraph("Flutter 3, Dart 3, Spring Boot 3.2.5, Java 21 OpenJDK, MySQL 8, Docker, Postman, VS Code et IntelliJ IDEA.")
    doc.add_heading("4.2 Galeries d'écrans réels de l'application", level=2)

    add_docx_fig('assets/illustrations/ui_home_mobile.png', "Figure 4.1 : Catalogue mobile et calcul géodésique Haversine", width=3.2)
    add_docx_fig('assets/illustrations/ui_site_details.png', "Figure 4.2 : Fiche détaillée du site patrimonial (Carabane)", width=3.2)
    add_docx_fig('assets/illustrations/ui_booking_form.png', "Figure 4.3 : Formulaire réactif FormState et sélection Wave/OM", width=3.2)
    add_docx_fig('assets/illustrations/ui_qr_ticket.png', "Figure 4.4 : Billetterie numérique et QR Code infalsifiable", width=3.2)
    add_docx_fig('assets/illustrations/ui_guide_dashboard.png', "Figure 4.5 : Espace Guide officiel, validation anti-rejeu et audit caisse", width=3.2)
    add_docx_fig('assets/illustrations/ui_desktop_responsive.png', "Figure 4.6 : Interface Web Responsive sur écran large (Desktop)", width=5.5)

    doc.add_heading("4.3 Algorithmes clés", level=2)
    doc.add_paragraph("1. Formule de Haversine pour le tri par proximité GPS en O(1).\n2. Encodage cryptographique du QR Code et validation atomique anti-rejeu côté contrôleur Spring Boot.")
    doc.add_heading("4.4 Stratégie de tests", level=2)
    doc.add_paragraph("Validation par tests unitaires JUnit 5, tests Flutter et grille complète des 10 scénarios fonctionnels (T-01 à T-10) validés avec succès.")

    doc.add_page_break()

    # Conclusion & Annexes
    doc.add_heading("CONCLUSION GÉNÉRALE & PERSPECTIVES", level=1)
    doc.add_paragraph("Bilan : Plateforme opérationnelle multiplateforme livrée et déployée avec succès. Perspectives : intégration des API marchandes officielles Wave/OM par webhooks et audioguide multilingue (Diola, Wolof, FR, EN).")

    doc.add_heading("BIBLIOGRAPHIE ET ANNEXES TECHNIQUES", level=1)
    doc.add_paragraph("Ouvrages de référence : Sommerville, Pressman, Clean Code (Robert C. Martin), Design Patterns (GoF), Normes ISO/IEC 25010 et 29119.")
    doc.add_paragraph("Annexe A : Synthèse du déploiement continu Cloud (Render & Aiven).")
    doc.add_paragraph("Annexe B : Extrait logique de validation anti-rejeu côté contrôleur Spring Boot.")

    doc.save(output_docx_path)
    print(f"[OK] Fichier Word DOCX complet généré avec succès : {output_docx_path}")


if __name__ == "__main__":
    pdf_out = "Memoire_L3_Informatique_UASZ_Syll_Faye.pdf"
    docx_out = "Memoire_L3_Informatique_UASZ_Syll_Faye.docx"
    generate_exact_pdf(pdf_out)
    generate_matching_docx(docx_out)
    print("[TERMINE] Le mémoire en PDF et Word avec toutes les illustrations a été construit avec succès !")
