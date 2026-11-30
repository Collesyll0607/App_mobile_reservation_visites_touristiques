"""
Générateur du rapport final de Projet Opérationnel (PDF + DOCX)
Université Assane Seck de Ziguinchor — Licence en Ingénierie Informatique (Génie Logiciel)
Auteurs : Collé SYLL (202300489) & Ndeye Thiamba FAYE (202300488)
Encadrant : M. Lamine FATY

Charte visuelle stricte : Noir (#111111) et Vert foncé institutionnel (#145C42).
Contenu 100 % aligné sur le code source réel, les 10 diagrammes UML fidèles (assets/uml/)
et les 6 captures réelles de l'application déployée (assets/screenshots_real/).
"""

import os
import pypdf
import docx
from docx.shared import Inches as DInches, Pt as DPt, RGBColor as DRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage, HRFlowable, KeepTogether
)
from reportlab.pdfgen import canvas

# Charte stricte : Noir et Vert foncé uniquement
C_GREEN = colors.HexColor("#145C42")
C_BLACK = colors.HexColor("#111111")
C_GRAY = colors.HexColor("#444444")
C_BORDER = colors.HexColor("#CCCCCC")
C_ROW_ALT = colors.HexColor("#F4F8F6")
C_CODE_BG = colors.HexColor("#F7F9F8")

DOCX_GREEN = DRGB(0x14, 0x5C, 0x42)
DOCX_BLACK = DRGB(0x11, 0x11, 0x11)


class SoberAcademicCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(total)
            super().showPage()
        super().save()

    def draw_header_footer(self, total_pages):
        if self._pageNumber == 1:
            return
        self.saveState()
        self.setFont("Times-Italic", 8.5)
        self.setFillColor(C_GRAY)
        self.setStrokeColor(C_BORDER)
        self.setLineWidth(0.5)
        self.line(20*mm, 16*mm, 190*mm, 16*mm)
        self.drawString(20*mm, 11.5*mm, "Projet opérationnel — UASZ / Licence en Ingénierie Informatique")
        self.drawRightString(190*mm, 11.5*mm, f"Page {self._pageNumber - 1} / {total_pages - 1}")
        self.restoreState()


def get_styles():
    base = getSampleStyleSheet()
    s = {}
    s['cover_univ'] = ParagraphStyle('CU', parent=base['Normal'], fontName='Times-Bold', fontSize=16, leading=20, textColor=C_GREEN, alignment=1, spaceAfter=10)
    s['cover_dept'] = ParagraphStyle('CD', parent=base['Normal'], fontName='Times-Bold', fontSize=11.5, leading=16, textColor=C_BLACK, alignment=1, spaceAfter=6)
    s['cover_title'] = ParagraphStyle('CT', parent=base['Normal'], fontName='Times-Bold', fontSize=12.5, leading=17, textColor=C_BLACK, alignment=1, spaceBefore=6, spaceAfter=18)
    s['cover_meta'] = ParagraphStyle('CM', parent=base['Normal'], fontName='Times-Roman', fontSize=10.5, leading=15, textColor=C_BLACK, alignment=0)
    s['cover_year'] = ParagraphStyle('CY', parent=base['Normal'], fontName='Times-Bold', fontSize=11, leading=14, textColor=C_BLACK, alignment=1)

    s['h1'] = ParagraphStyle('H1', parent=base['Normal'], fontName='Times-Bold', fontSize=14.5, leading=18, textColor=C_GREEN, spaceBefore=6, spaceAfter=4, keepWithNext=True)
    s['h2'] = ParagraphStyle('H2', parent=base['Normal'], fontName='Times-Bold', fontSize=11.5, leading=15, textColor=C_GREEN, spaceBefore=10, spaceAfter=4, keepWithNext=True)
    s['h3'] = ParagraphStyle('H3', parent=base['Normal'], fontName='Times-Bold', fontSize=10.2, leading=13.5, textColor=C_BLACK, spaceBefore=7, spaceAfter=3, keepWithNext=True)
    s['body'] = ParagraphStyle('B', parent=base['Normal'], fontName='Times-Roman', fontSize=10.5, leading=14.5, textColor=C_BLACK, alignment=4, spaceAfter=5.5)
    s['bullet'] = ParagraphStyle('BL', parent=s['body'], leftIndent=14, firstLineIndent=-8, spaceAfter=3.5)
    s['th'] = ParagraphStyle('TH', parent=base['Normal'], fontName='Times-Bold', fontSize=9, leading=11.5, textColor=colors.white, alignment=0)
    s['td'] = ParagraphStyle('TD', parent=base['Normal'], fontName='Times-Roman', fontSize=8.8, leading=11.5, textColor=C_BLACK, alignment=0)
    s['td_c'] = ParagraphStyle('TDC', parent=s['td'], alignment=1)
    s['t_title'] = ParagraphStyle('TT', parent=base['Normal'], fontName='Times-Bold', fontSize=9.2, leading=12, textColor=C_GREEN, alignment=0, spaceBefore=6, spaceAfter=3, keepWithNext=True)
    s['caption'] = ParagraphStyle('CAP', parent=base['Normal'], fontName='Times-Italic', fontSize=9, leading=11.5, textColor=C_BLACK, alignment=1, spaceBefore=3, spaceAfter=8)
    s['code'] = ParagraphStyle('CODE', parent=base['Normal'], fontName='Courier', fontSize=8, leading=10.5, textColor=C_BLACK)
    s['toc'] = ParagraphStyle('TOC', parent=base['Normal'], fontName='Times-Roman', fontSize=9.5, leading=13, textColor=C_BLACK)
    return s


def make_table(s, headers, rows, widths):
    data = [[Paragraph(h, s['th']) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), s['td']) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), C_GREEN),
        ('GRID', (0, 0), (-1, -1), 0.5, C_BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, C_ROW_ALT]),
    ]))
    return t


def code_box(s, text):
    html = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br/>').replace(' ', '&nbsp;')
    t = Table([[Paragraph(html, s['code'])]], colWidths=[170*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), C_CODE_BG),
        ('BOX', (0, 0), (-1, -1), 0.7, C_GREEN),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 7),
        ('RIGHTPADDING', (0, 0), (-1, -1), 7),
    ]))
    return t


def fig_block(s, path, w_mm, h_mm, caption):
    if not os.path.exists(path):
        return Paragraph(f"[Illustration manquante : {path}]", s['caption'])
    return KeepTogether([
        Spacer(1, 3),
        RLImage(path, width=w_mm*mm, height=h_mm*mm),
        Paragraph(caption, s['caption']),
    ])


# =============================================================================
# DONNÉES STRUCTURÉES (PARTAGÉES ENTRE PDF ET DOCX)
# =============================================================================
GLOSSAIRE_ROWS = [
    ("API", "Application Programming Interface (interface de programmation applicative)."),
    ("BCrypt", "Algorithme de hachage cryptographique adaptatif utilisé pour sécuriser les mots de passe."),
    ("CRUD", "Create, Read, Update, Delete (opérations de base sur les données persistantes)."),
    ("DTO", "Data Transfer Object (objet dédié au transfert de données entre l'API et le client)."),
    ("GL", "Génie Logiciel."),
    ("IoC", "Inversion of Control (injection de dépendances gérée par Spring)."),
    ("JPA", "Jakarta Persistence API (spécification de persistance objet-relationnelle en Java)."),
    ("JSON", "JavaScript Object Notation (format textuel léger d'échange de données)."),
    ("Offline-First", "Approche de conception garantissant la consultation des données sans connexion active."),
    ("OSRM", "Open Source Routing Machine (service de calcul d'itinéraires routiers sur OpenStreetMap)."),
    ("QR Code", "Quick Response Code (code-barres bidimensionnel encodant la référence du billet)."),
    ("RACI", "Matrice des responsabilités : Responsible, Accountable, Consulted, Informed."),
    ("REST", "Representational State Transfer (style d'architecture pour services web HTTP)."),
    ("SNI", "Server Name Indication (extension TLS permettant d'identifier l'hôte cible derrière un proxy)."),
    ("SSL / TLS", "Protocoles de chiffrement des échanges réseau (HTTPS et JDBC sécurisé)."),
    ("UASZ", "Université Assane Seck de Ziguinchor."),
    ("UML", "Unified Modeling Language (langage de modélisation unifié)."),
]

TECH_ROWS = [
    ("Frontend Mobile et Web", "Flutter 3 (Dart 3)", "React Native, Ionic",
     "Base de code unique pour Android et Web, typage fort avec null safety, rendu fluide et composants Material 3."),
    ("Backend API REST", "Spring Boot 3.2.5 (Java 21)", "Node.js (Express), Django",
     "Typage statique robuste, Spring Data JPA, MapStruct, spring-security-crypto (BCrypt) et organisation modulaire."),
    ("Base de données", "MySQL 8 (Aiven Cloud)", "MongoDB, PostgreSQL",
     "Modèle relationnel adapté aux entités sites, réservations, utilisateurs et avis ; hébergement managé avec SSL."),
    ("Cartographie", "flutter_map + latlong2 + geolocator", "Google Maps SDK",
     "Solution libre basée sur OpenStreetMap, sans facturation de clé API, compatible Web et mobile."),
    ("Déploiement Cloud", "Docker + Render + Nginx", "Serveur VPS manuel",
     "Portabilité entre local et production, déploiement automatisé depuis Git, proxy /api/ via Nginx Alpine."),
]

RACI_ROWS = [
    ("Analyse des besoins et modélisation UML", "R", "R", "A / C"),
    ("Backend Spring Boot, API REST et MySQL", "R / A", "C", "I"),
    ("Déploiement Docker, Render et Aiven", "R / A", "C", "I"),
    ("Auth, catalogue, carte, Haversine et avis", "R / A", "C", "I"),
    ("Réservation, paiement, favoris, billet QR et espace guide", "C", "R / A", "I"),
    ("Tests automatisés et rédaction du rapport", "R", "R", "A"),
]

US_ROWS = [
    ("US-01", "Touriste", "Consulter le catalogue des sites et connaître leur distance.",
     "Étant donné une position GPS ou un point de référence à Ziguinchor, quand la fiche ou la carte s'ouvre, alors la distance en km calculée par Haversine s'affiche."),
    ("US-02", "Touriste", "Consulter les sites, favoris et billets hors ligne.",
     "Étant donné une coupure réseau, quand l'utilisateur ouvre l'application, alors les sites embarqués, les favoris et les réservations en cache SharedPreferences restent accessibles."),
    ("US-03", "Touriste", "Filtrer le catalogue par thématique et rechercher un site.",
     "Quand un filtre ou un mot-clé est saisi, alors la liste affichée se met à jour immédiatement."),
    ("US-04", "Touriste", "Publier un avis et une note sur un site visité.",
     "Étant donné un avis renseigné, quand il est envoyé via POST /api/avis, alors il est enregistré en base et visible sur la fiche du site."),
    ("US-05", "Touriste", "Réserver une visite avec un formulaire contrôlé et un guide optionnel.",
     "Étant donné des champs valides dans FormState, quand le formulaire est soumis, alors le montant total (tarif entrée × effectif + tarif guide éventuel) est calculé."),
    ("US-06", "Touriste", "Choisir un mode de paiement (Wave, Orange Money ou sur place).",
     "Quand le mode est validé, alors la réservation prend le statut CONFIRMEE (paiement mobile simulé) ou EN_ATTENTE (mode SUR_PLACE)."),
    ("US-07", "Touriste", "Obtenir un billet numérique avec QR Code et pouvoir annuler.",
     "Étant donné une réservation enregistrée, quand le billet s'ouvre, alors un QR Code encodant sa référence unique ZIG-xxxxx s'affiche."),
    ("US-08", "Guide", "Valider un billet dans l'espace guide avec contrôle anti-rejeu.",
     "Étant donné un billet valide, quand le guide saisit sa référence et valide, alors le statut passe à EFFECTUEE ; toute seconde validation est refusée (HTTP 409)."),
    ("US-09", "Guide", "Suivre les visites planifiées et les encaissements en espèces.",
     "Quand le tableau de bord guide est ouvert, alors le nombre de visites à venir, effectuées et le montant encaissé au guichet sont affichés."),
]

FUNC_ROWS = [
    ("F1", "Authentification et profils", "Inscription, connexion, mise à jour du profil et réinitialisation du mot de passe synchronisés avec MySQL (BCrypt) et cache local."),
    ("F2", "Catalogue, carte et Haversine", "Présentation des sites patrimoniaux, filtres thématiques, carte interactive (flutter_map), itinéraire OSRM et calcul de distance par Haversine."),
    ("F3", "Favoris et avis visiteurs", "Sauvegarde locale des sites favoris dans SharedPreferences et publication d'avis notés persistés dans avis_mobile."),
    ("F4", "Réservation et paiement hybride", "Formulaire réactif FormState (date, créneau, nombre de personnes, guide optionnel), calcul automatique du montant, paiement Wave/OM simulé ou SUR_PLACE."),
    ("F5", "Billetterie QR Code", "Génération d'un billet numérique affichant les informations de visite et un QR Code (qr_flutter) encodant le code unique ZIG-xxxxx."),
    ("F6", "Espace guide et contrôle anti-rejeu", "Accès protégé par code PIN de démonstration (2026), recherche par référence, passage au statut EFFECTUEE avec refus serveur HTTP 409 en cas de doublon, suivi de caisse."),
]

PKG_ROWS = [
    ("Frontend Flutter", "lib/core (config, models, theme, utils, widgets)", "Configuration API (ApiConfig), modèles Dart, thème Material 3, médias et composants partagés."),
    ("Frontend Flutter", "lib/features_colle (auth, catalogue, map, reviews, splash)", "Authentification, accueil, catalogue, fiche détail, carte GPS/Haversine, avis et écran d'accueil."),
    ("Frontend Flutter", "lib/features_thiamba (reservation, payment, ticketing, guide, my_bookings, favorites, services)", "Formulaire de réservation, paiement, billet QR, espace guide, suivi des réservations, favoris et services REST/cache."),
    ("Backend Spring Boot", "sn.zig.patrimoine.controller & exception", "4 contrôleurs REST (Patrimoine, ReservationMobile, AuthMobile, AvisMobile) et GlobalExceptionHandler."),
    ("Backend Spring Boot", "sn.zig.patrimoine.service, dto & mappers", "Couche service IPatrimoineService / PatrimoineServiceImpl, PatrimoineDto et mapper MapStruct."),
    ("Backend Spring Boot", "sn.zig.patrimoine.model & repository", "5 entités JPA mappées sur MySQL 8, 5 interfaces JpaRepository et MsDataInitializer."),
]

PATTERN_ROWS = [
    ("Factory Method", "Création (GoF)", "Méthodes factory fromJson() sur les modèles Dart (Patrimoine, Reservation, Utilisateur, Avis) pour instancier des objets typés depuis le JSON de l'API."),
    ("Builder", "Création (GoF)", "Annotation Lombok @Builder sur les entités JPA pour construire des instances lisibles dans MsDataInitializer et les tests unitaires."),
    ("DTO & Mapper", "Architecture", "Découplage entre l'entité Patrimoine et PatrimoineDto via l'interface MapStruct PatrimoineMapper."),
    ("Repository", "Architecture", "Interfaces Spring Data JPA (PatrimoineRepository, ReservationMobileRepository, etc.) abstrayant les requêtes SQL."),
    ("Injection de dépendances (IoC)", "Architecture Spring", "Injection par constructeur (@RequiredArgsConstructor) facilitant le remplacement par des mocks Mockito lors des tests unitaires."),
    ("Gestion réactive d'état", "Interface Flutter", "Utilisation de FormState, StatefulWidget et copyWith() pour valider les formulaires et mettre à jour l'interface sans mutation directe."),
]

TESTS_AUTO_ROWS = [
    ("Backend (JUnit 5 + Mockito)", "ReservationMobileControllerTest", "6 tests",
     "Création (201), validation CONFIRMEE -> EFFECTUEE (200), rejet anti-rejeu EFFECTUEE -> EFFECTUEE (409), rejet ANNULEE -> EFFECTUEE (400), code inconnu (404), statut invalide (400).", "6 / 6 réussis"),
    ("Backend (JUnit 5 + Mockito)", "AuthMobileControllerTest", "4 tests",
     "Inscription avec hachage BCrypt dans les deux tables (201), connexion valide sans exposition du mot de passe (200), mot de passe erroné (401), liste /users sans champ password.", "4 / 4 réussis"),
    ("Frontend (flutter test)", "business_logic_test.dart", "5 tests",
     "Formule de Haversine (distance nulle, Ziguinchor–Carabane, Ziguinchor–Cap Skirring), sérialisation JSON Reservation et méthode copyWith().", "5 / 5 réussis"),
    ("Frontend (flutter test)", "ui_redesign_test.dart", "6 tests",
     "Désérialisation Patrimoine.fromJson, thématiques SiteMediaHelper, rendu SplashScreen, MainNavigationShell, HomeScreen et filtres SitesListScreen sur mobile et desktop.", "6 / 6 réussis"),
    ("Analyse statique", "flutter analyze lib/", "Analyse complète",
     "Vérification du typage strict, du null safety et des règles flutter_lints sur l'ensemble du dossier lib/.", "0 erreur, 0 alerte"),
]

TESTS_FONC_ROWS = [
    ("TF-01", "Chargement du catalogue déployé", "Affichage des sites patrimoniaux depuis l'API Render / MySQL Aiven", "Observé sur casamance-frontend.onrender.com"),
    ("TF-02", "Consultation d'une fiche et distance", "Affichage galerie photo, tarif et bouton Réserver", "Observé sur l'application déployée"),
    ("TF-03", "Validation du formulaire FormState", "Blocage des champs vides et calcul dynamique du montant", "Observé sur l'application déployée"),
    ("TF-04", "Réservation Wave / OM vs SUR_PLACE", "Attribution des statuts CONFIRMEE et EN_ATTENTE", "Vérifié par tests et démonstration"),
    ("TF-05", "Affichage du billet QR Code", "Rendu du QR Code encodant la référence ZIG-xxxxx", "Vérifié dans l'application"),
    ("TF-06", "Accès espace guide (PIN 2026)", "Ouverture du tableau de bord, compteurs et caisse espèces", "Observé sur l'application déployée"),
    ("TF-07", "Contrôle anti-rejeu sur second passage", "Refus HTTP 409 côté serveur et blocage côté interface guide", "Vérifié par test automatisé MockMvc"),
    ("TF-08", "Bascule hors ligne (SharedPreferences)", "Lecture locale des favoris/réservations et catalogue embarqué", "Vérifié lors des coupures réseau"),
]


def create_pdf_story(s, page_map=None):
    if page_map is None:
        page_map = {}

    def pg(key):
        val = page_map.get(key)
        return str(val) if val else "..."

    story = []

    # =========================================================================
    # PAGE DE GARDE (fidèle à la version corrigée par l'encadrant)
    # =========================================================================
    story.append(Spacer(1, 8))
    story.append(Paragraph("UNIVERSITÉ ASSANE SECK DE ZIGUINCHOR", s['cover_univ']))

    logo_path = "assets/images/logo_uasz.jpeg"
    if os.path.exists(logo_path):
        story.append(RLImage(logo_path, width=28*mm, height=28*mm))
        story.append(Spacer(1, 6))

    story.append(Paragraph("UFR DES SCIENCES ET TECHNOLOGIES", s['cover_dept']))
    story.append(Paragraph("Département Informatique", s['cover_dept']))
    story.append(Paragraph("Licence en Ingénierie Informatique (Génie Logiciel)", s['cover_dept']))
    story.append(HRFlowable(width="55%", thickness=0.8, color=C_BLACK, spaceBefore=6, spaceAfter=10))
    story.append(Paragraph("Projet opérationnel", s['cover_dept']))
    story.append(Paragraph(
        "Projet : Conception et implémentation d'une application mobile et web de découverte et de réservation de visites touristiques et culturelles en Casamance",
        s['cover_title']
    ))
    story.append(Spacer(1, 14))

    meta_tbl = Table([
        [
            Paragraph("<b>Présenté et soutenu par :</b><br/>- 202300489 Collé SYLL<br/>- 202300488 Ndeye Thiamba FAYE", s['cover_meta']),
            Paragraph("<b>Encadrant :</b><br/>M. Lamine FATY<br/>Enseignant-Chercheur, UASZ", s['cover_meta'])
        ]
    ], colWidths=[95*mm, 75*mm])
    meta_tbl.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    story.append(meta_tbl)
    story.append(Spacer(1, 48))
    story.append(Paragraph("Année universitaire : 2025-2026", s['cover_year']))
    story.append(PageBreak())

    # =========================================================================
    # REMERCIEMENTS
    # =========================================================================
    story.append(Paragraph("Remerciements", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=10))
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
        "Nous remercions également notre encadrant, Monsieur Lamine FATY, Enseignant-Chercheur au Département Informatique de l'UASZ, "
        "pour sa disponibilité et ses orientations tout au long de la réalisation de ce projet, ainsi que l'ensemble du corps professoral "
        "du Département Informatique et de l'UFR Sciences et Technologies.",
        s['body']
    ))
    story.append(Paragraph(
        "Enfin, nous exprimons notre gratitude à nos camarades de promotion et à toutes les personnes qui, de près ou de loin, "
        "ont contribué par leur soutien à l'aboutissement de ce travail.",
        s['body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # RÉSUMÉ TECHNIQUE
    # =========================================================================
    story.append(Paragraph("Résumé technique", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=10))
    story.append(Paragraph(
        "<b>Contexte.</b> La Casamance possède un patrimoine culturel, historique et naturel riche, mais sa valorisation reste freinée "
        "par la dispersion de l'information touristique, l'instabilité de la connectivité mobile dans certaines zones et une gestion majoritairement manuelle des réservations et des encaissements.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Mission principale.</b> Ce projet opérationnel vise à concevoir et implémenter une application multiplateforme (mobile Android et Web) "
        "permettant de découvrir les sites touristiques casamançais avec calcul de distance géographique, de consulter une carte interactive, "
        "de gérer des favoris et des avis, de réserver une visite avec paiement mobile simulé (Wave et Orange Money) ou règlement sur place, "
        "d'obtenir un billet numérique avec QR Code et d'offrir aux guides un espace dédié de contrôle et de suivi des encaissements.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Stack technique.</b> La solution suit une architecture 3-tiers découplée. La couche présentation est développée avec Flutter 3 (Dart 3) "
        "selon Material 3 et utilise SharedPreferences pour conserver localement les favoris, les réservations et la session hors ligne, ainsi qu'un jeu de données embarqué pour le catalogue. "
        "La couche métier repose sur une API REST Spring Boot 3.2.5 (Java 21) intégrant le hachage BCrypt des mots de passe, un gestionnaire global d'exceptions (@RestControllerAdvice) "
        "et un contrôle anti-rejeu serveur (HTTP 409 Conflict) sur la validation des billets. Les données sont stockées dans MySQL 8 sur le cloud managé Aiven. "
        "Le frontend (Flutter Web servi par Nginx Alpine avec proxy /api/) et le backend (Docker multi-étapes JRE 21 Alpine) sont déployés sur Render.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Méthode de gestion de projet.</b> Le travail en binôme a été conduit de manière itérative selon les principes d'Agile Scrum, "
        "avec un découpage fonctionnel par branches Git (colle-dev, thiamba-dev, develop, main), des revues de code croisées et un suivi régulier avec l'encadrant.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Mots-clés :</b> Génie Logiciel, Architecture 3-Tiers, Flutter, Spring Boot 3, MySQL 8, Mode hors ligne, Billetterie QR Code, Formule de Haversine, Agile Scrum, Casamance.",
        s['body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # GLOSSAIRE ET SIGLES
    # =========================================================================
    story.append(Paragraph("Glossaire et sigles", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))
    story.append(Paragraph(
        "Le tableau suivant recense les principaux sigles et termes techniques employés dans ce rapport.",
        s['body']
    ))
    story.append(Paragraph("Tableau 1 : Glossaire des sigles et termes techniques", s['t_title']))
    story.append(make_table(s, ["Sigle / Terme", "Signification"], GLOSSAIRE_ROWS, [36*mm, 134*mm]))
    story.append(PageBreak())

    # =========================================================================
    # SOMMAIRE, LISTE DES FIGURES ET LISTE DES TABLEAUX
    # =========================================================================
    story.append(Paragraph("Sommaire", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    toc_entries = [
        ("<b>Remerciements</b>", pg('remerciements')),
        ("<b>Résumé technique</b>", pg('resume')),
        ("<b>Glossaire et sigles</b>", pg('glossaire')),
        ("<b>Introduction</b>", pg('intro')),
        ("<b>Chapitre 1 : Gestion de projet et approche méthodologique</b>", pg('chap1')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;1.1 Contexte technique du projet", pg('chap1')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;1.2 Méthodologie Agile Scrum, rituels et gestion du backlog", pg('sec12')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;1.3 Qualité exigée : tests, dette technique et normes de codage", pg('sec13')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;1.4 Justification des choix technologiques", pg('sec14')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;1.5 Répartition des rôles et matrice RACI", pg('sec15')),
        ("<b>Chapitre 2 : Spécification et analyse des besoins</b>", pg('chap2')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;2.1 Recueil des besoins", pg('chap2')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;2.2 Acteurs, User Stories et critères d'acceptation", pg('sec22')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;2.3 Spécification des besoins fonctionnels", pg('sec23')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;2.4 Spécification des besoins non fonctionnels et contraintes", pg('sec24')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;2.5 Modélisation UML des besoins", pg('sec25')),
        ("<b>Chapitre 3 : Conception du système</b>", pg('chap3')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;3.1 Architecture logicielle 3-tiers", pg('chap3')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;3.2 Diagramme de composants", pg('sec32')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;3.3 Diagramme de packages", pg('sec33')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;3.4 Diagramme de déploiement", pg('sec34')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;3.5 Diagramme de classes métier", pg('sec35')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;3.6 Diagramme d'objets", pg('sec36')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;3.7 Patrons de conception appliqués et justifiés", pg('sec37')),
        ("<b>Chapitre 4 : Implémentation et test fonctionnel</b>", pg('chap4')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;4.1 Outils et technologies utilisés", pg('chap4')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;4.2 Développement de la solution et captures de l'application", pg('sec42')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;4.3 Description des algorithmes clés", pg('sec43')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;4.4 Gestion des exceptions, sécurité et résilience réseau", pg('sec44')),
        ("&nbsp;&nbsp;&nbsp;&nbsp;4.5 Tests unitaires, d'intégration et fonctionnels", pg('sec45')),
        ("<b>Conclusion générale</b>", pg('conclusion')),
        ("<b>Bibliographie et annexes</b>", pg('biblio')),
    ]
    toc_tbl = Table([[Paragraph(l, s['toc']), Paragraph(p, ParagraphStyle('TR', parent=s['toc'], alignment=2))] for l, p in toc_entries],
                    colWidths=[152*mm, 18*mm])
    toc_tbl.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 0.25, C_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(toc_tbl)
    story.append(PageBreak())

    # Liste des figures et tableaux
    story.append(Paragraph("Liste des figures et des tableaux", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))
    story.append(Paragraph("Liste des figures", s['h2']))
    fig_list = [
        ("Figure 2.1 : Diagramme de cas d'utilisation du système", pg('f21')),
        ("Figure 2.2 : Diagramme de séquence — Réservation et affichage du billet QR Code", pg('f22')),
        ("Figure 2.3 : Diagramme de séquence — Validation d'un billet par le guide et contrôle anti-rejeu", pg('f23')),
        ("Figure 2.4 : Diagramme d'activités — Parcours complet de réservation", pg('f24')),
        ("Figure 2.5 : Diagramme d'états-transitions d'une réservation", pg('f25')),
        ("Figure 3.1 : Diagramme de composants du système distribué", pg('f31')),
        ("Figure 3.2 : Diagramme de packages (Flutter et Spring Boot)", pg('f32')),
        ("Figure 3.3 : Diagramme de déploiement sur Render et Aiven", pg('f33')),
        ("Figure 3.4 : Diagramme de classes métier (entités JPA et références logiques)", pg('f34')),
        ("Figure 3.5 : Diagramme d'objets — Validation d'une visite à l'Île de Carabane", pg('f35')),
        ("Figure 4.1 : Captures mobiles — Écran d'accueil et catalogue des sites (390×844)", pg('f41')),
        ("Figure 4.2 : Captures mobiles — Fiche détaillée d'un site et formulaire de réservation", pg('f42')),
        ("Figure 4.3 : Capture mobile — Espace guide, validation de billet et suivi de caisse", pg('f43')),
        ("Figure 4.4 : Capture desktop — Interface Web responsive (1280×800)", pg('f44')),
    ]
    ft = Table([[Paragraph(l, s['toc']), Paragraph(p, ParagraphStyle('TR', parent=s['toc'], alignment=2))] for l, p in fig_list],
               colWidths=[152*mm, 18*mm])
    ft.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), 0.25, C_BORDER), ('TOPPADDING', (0, 0), (-1, -1), 1.8), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.8)]))
    story.append(ft)
    story.append(Spacer(1, 8))

    story.append(Paragraph("Liste des tableaux", s['h2']))
    tbl_list = [
        ("Tableau 1 : Glossaire des sigles et termes techniques", pg('glossaire')),
        ("Tableau 2 : Justification des choix technologiques", pg('sec14')),
        ("Tableau 3 : Matrice RACI de répartition des responsabilités", pg('sec15')),
        ("Tableau 4 : Synthèse des User Stories et critères d'acceptation (Gherkin)", pg('sec22')),
        ("Tableau 5 : Spécification des modules fonctionnels (F1 à F6)", pg('sec23')),
        ("Tableau 6 : Organisation réelle des packages frontend et backend", pg('sec33')),
        ("Tableau 7 : Patrons de conception appliqués dans le projet", pg('sec37')),
        ("Tableau 8 : Synthèse des tests automatisés et de l'analyse statique exécutés", pg('sec45')),
        ("Tableau 9 : Scénarios fonctionnels vérifiés sur l'application", pg('t9')),
    ]
    tt = Table([[Paragraph(l, s['toc']), Paragraph(p, ParagraphStyle('TR', parent=s['toc'], alignment=2))] for l, p in tbl_list],
               colWidths=[152*mm, 18*mm])
    tt.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), 0.25, C_BORDER), ('TOPPADDING', (0, 0), (-1, -1), 1.8), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.8)]))
    story.append(tt)
    story.append(PageBreak())

    # =========================================================================
    # INTRODUCTION
    # =========================================================================
    story.append(Paragraph("Introduction", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    story.append(Paragraph("1. Contexte du projet", s['h2']))
    story.append(Paragraph(
        "Située au sud du Sénégal, la région naturelle de Casamance dispose d'un patrimoine touristique et culturel varié, "
        "qui associe des sites historiques comme l'île de Carabane, des lieux de mémoire tels que le Mémorial Le Joola, "
        "des réalisations architecturales traditionnelles comme les cases à impluvium d'Enampore et de Mlomp, ainsi que des espaces écotouristiques. "
        "Pourtant, la découverte et l'organisation des visites se heurtent encore à plusieurs obstacles pratiques : l'information sur les sites et les tarifs "
        "reste dispersée, les réservations se font majoritairement par téléphone ou sur place, et la couverture réseau mobile demeure instable dans certaines zones rurales ou insulaires.",
        s['body']
    ))
    story.append(Paragraph(
        "En parallèle, l'usage répandu du smartphone et des services de paiement mobile au Sénégal (Wave et Orange Money) ouvre la voie à une modernisation simple et accessible. "
        "Centraliser la découverte des sites, la réservation et la validation des billets dans une même plateforme améliore l'expérience des visiteurs tout en fournissant aux guides un outil de suivi fiable.",
        s['body']
    ))

    story.append(Paragraph("2. Problématique technique", s['h2']))
    story.append(Paragraph(
        "Du point de vue du génie logiciel, concevoir une telle application soulève une question précise : "
        "<i>comment bâtir une architecture logicielle distribuée (mobile et Web), découplée et sécurisée, capable de maintenir la consultation des données essentielles hors ligne, "
        "d'empêcher la double validation d'un billet numérique par QR Code et de concilier le paiement mobile simulé avec le règlement sur place ?</i>",
        s['body']
    ))

    story.append(Paragraph("3. Objectifs et intérêt du rapport", s['h2']))
    story.append(Paragraph(
        "L'objectif général du projet est de livrer une plateforme opérationnelle déployée en ligne couvrant tout le cycle d'une visite, "
        "de la découverte géographique jusqu'au pointage par le guide. Les objectifs spécifiques consistent à appliquer les bonnes pratiques du génie logiciel : "
        "conduite de projet structurée, spécification et modélisation UML fidèles au système, conception 3-tiers découplée, sécurisation des opérations sensibles "
        "(hachage BCrypt, contrôle anti-rejeu serveur) et validation par des tests automatisés.",
        s['body']
    ))

    story.append(Paragraph("4. Annonce du plan", s['h2']))
    story.append(Paragraph(
        "Ce rapport s'organise en quatre chapitres. Le premier présente la gestion de projet, la méthodologie suivie, les choix techniques et la répartition des tâches au sein du binôme. "
        "Le deuxième détaille la spécification des besoins, les User Stories et les diagrammes UML comportementaux. "
        "Le troisième expose la conception logicielle 3-tiers, les diagrammes structurels et les patrons appliqués. "
        "Le quatrième présente l'implémentation concrète, les captures réelles de l'application, les algorithmes clés, la sécurité et les résultats des tests, avant la conclusion générale.",
        s['body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 1
    # =========================================================================
    story.append(Paragraph("Chapitre 1 : Gestion de projet et approche méthodologique", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    story.append(Paragraph("1.1 Contexte technique du projet", s['h2']))
    story.append(Paragraph(
        "Le terrain casamançais impose trois contraintes techniques dès la phase de cadrage. D'abord, la diversité des appareils utilisés "
        "(smartphones Android pour les visiteurs et les guides, navigateurs Web pour la consultation sur ordinateur) oriente le projet vers une base de code multiplateforme unique. "
        "Ensuite, l'instabilité de la connexion mobile dans les zones insulaires exige un mécanisme de repli local afin que les favoris, les réservations et les informations de base restent consultables sans réseau. "
        "Enfin, l'intégrité des réservations impose un contrôle strict afin d'éviter qu'un même billet soit validé deux fois.",
        s['body']
    ))

    story.append(Paragraph("1.2 Méthodologie Agile Scrum, rituels et gestion du backlog", s['h2']))
    story.append(Paragraph(
        "Pour avancer progressivement et intégrer rapidement les retours de notre encadrant, nous avons adopté une démarche itérative inspirée d'Agile Scrum [5]. "
        "Le projet a été découpé en itérations hebdomadaires courtes, chacune aboutissant à un incrément vérifiable. "
        "Les fonctionnalités ont été recensées dans un backlog priorisé puis déclinées en tâches techniques réparties entre les deux membres du binôme. "
        "Le suivi s'est appuyé sur des points réguliers de synchronisation, des démonstrations d'avancement avec l'encadrant et un flux Git structuré en quatre branches "
        "(colle-dev, thiamba-dev, develop et main) avec 49 commits et des revues croisées avant fusion.",
        s['body']
    ))

    story.append(Paragraph("1.3 Qualité exigée : tests, dette technique et normes de codage", s['h2']))
    story.append(Paragraph(
        "La qualité du code a été guidée par les critères de la norme ISO/IEC 25010 [6] (fiabilité, maintenabilité, sécurité et utilisabilité). "
        "Côté Flutter, le mode sound null safety de Dart 3 et les règles flutter_lints sont activés, et la commande flutter analyze lib/ est exécutée pour vérifier l'absence d'erreurs et d'avertissements. "
        "Côté Java, le code respecte les conventions Spring Boot et s'appuie sur Lombok et MapStruct pour limiter le code répétitif, dans l'esprit des principes de propreté de Clean Code [3].",
        s['body']
    ))
    story.append(Paragraph(
        "La vérification combine des tests unitaires automatisés sur la logique critique (contrôle anti-rejeu, hachage BCrypt, formule de Haversine, sérialisation JSON), "
        "des tests de widgets Flutter et une recette fonctionnelle sur l'application déployée. "
        "La dette technique identifiée pendant le développement — notamment l'accès direct aux repositories sur trois contrôleurs secondaires — est documentée de manière transparente dans ce rapport.",
        s['body']
    ))

    story.append(Paragraph("1.4 Justification des choix technologiques", s['h2']))
    story.append(Paragraph(
        "Chaque technologie a été retenue après comparaison selon sa maturité, sa productivité en équipe réduite et sa compatibilité avec un déploiement cloud gratuit en contexte universitaire.",
        s['body']
    ))
    story.append(Paragraph("Tableau 2 : Justification des choix technologiques", s['t_title']))
    story.append(make_table(s, ["Domaine", "Choix retenu", "Alternatives écartées", "Justification technique"], TECH_ROWS, [30*mm, 34*mm, 30*mm, 76*mm]))

    story.append(Paragraph("1.5 Répartition des rôles et matrice RACI", s['h2']))
    story.append(Paragraph(
        "Le travail a été partagé en deux pôles complémentaires reflétés directement dans l'arborescence du code source (features_colle et features_thiamba), "
        "tout en conservant une compréhension commune de l'architecture globale. Le tableau 3 synthétise cette répartition selon la matrice RACI (R : Réalisateur, A : Approbateur, C : Consulté, I : Informé).",
        s['body']
    ))
    story.append(Paragraph("Tableau 3 : Matrice RACI de répartition des responsabilités", s['t_title']))
    story.append(make_table(s, ["Activité / Module", "Collé SYLL", "Ndeye Thiamba FAYE", "Encadrant (M. FATY)"], RACI_ROWS, [74*mm, 32*mm, 34*mm, 30*mm]))
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 2
    # =========================================================================
    story.append(Paragraph("Chapitre 2 : Spécification et analyse des besoins", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    story.append(Paragraph("2.1 Recueil des besoins", s['h2']))
    story.append(Paragraph(
        "Les besoins ont été identifiés à partir de l'observation des pratiques touristiques locales en Casamance, d'échanges informels avec des acteurs du terrain, "
        "de l'étude de plateformes existantes de réservation et de réunions de cadrage régulières avec notre encadrant. "
        "Cette démarche a permis de dégager les priorités concrètes : accès rapide aux informations clés d'un site, repérage géographique, réservation simple avec paiement mobile ou règlement sur place, et outil de contrôle utilisable par un guide.",
        s['body']
    ))

    story.append(Paragraph("2.2 Acteurs, User Stories et critères d'acceptation", s['h2']))
    story.append(Paragraph(
        "L'application fait intervenir deux acteurs opérationnels dans l'interface : le <b>Touriste</b> (qui consulte le catalogue, explore la carte, gère ses favoris, publie des avis, réserve et présente son billet QR Code) "
        "et le <b>Guide touristique</b> (qui accède à l'espace guide pour vérifier les réservations, valider les visites effectuées et suivre les encaissements en espèces). "
        "L'administration du catalogue (CRUD sur /api/patrimoines) s'effectue directement via l'API REST ou la base de données, sans interface dédiée dans cette version.",
        s['body']
    ))
    story.append(Paragraph("Tableau 4 : Synthèse des User Stories et critères d'acceptation (Gherkin)", s['t_title']))
    story.append(make_table(s, ["ID", "Acteur", "User Story", "Critère d'acceptation (Gherkin)"], US_ROWS, [15*mm, 18*mm, 49*mm, 88*mm]))

    story.append(Paragraph("2.3 Spécification des besoins fonctionnels", s['h2']))
    story.append(Paragraph(
        "Les exigences utilisateur se traduisent en six modules fonctionnels (F1 à F6) couvrant l'ensemble du parcours applicatif.",
        s['body']
    ))
    story.append(Paragraph("Tableau 5 : Spécification des modules fonctionnels (F1 à F6)", s['t_title']))
    story.append(make_table(s, ["Code", "Module fonctionnel", "Description détaillée"], FUNC_ROWS, [14*mm, 44*mm, 112*mm]))

    story.append(Paragraph("2.4 Spécification des besoins non fonctionnels et contraintes", s['h2']))
    story.append(Paragraph(
        "<b>Performance et réactivité.</b> Les appels réseau côté Flutter sont protégés par des délais d'expiration courts (2 à 4 secondes) afin d'éviter le blocage de l'interface. "
        "L'affichage immédiat des données locales ou embarquées atténue l'effet du démarrage à froid du serveur sur l'hébergement gratuit Render.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Sécurité.</b> Les mots de passe sont hachés avec BCrypt dans les tables utilisateurs et comptes_mobile et ne sont jamais renvoyés dans les réponses JSON de l'API. "
        "La validation d'un billet est protégée côté serveur par un contrôle anti-rejeu qui rejette toute seconde validation d'un billet déjà au statut EFFECTUEE (HTTP 409 Conflict). "
        "Les échanges entre le backend et MySQL sur Aiven transitent par une connexion JDBC chiffrée SSL/TLS configurée par variables d'environnement.",
        s['body']
    ))
    story.append(Paragraph(
        "<b>Évolutivité et maintenabilité.</b> L'API REST sans état permet de faire évoluer séparément l'application cliente et le serveur, et prépare le branchement ultérieur des API marchandes réelles Wave et Orange Money. "
        "L'interface suit les composants Material 3 et s'adapte aux écrans mobiles comme aux navigateurs de bureau.",
        s['body']
    ))
    story.append(PageBreak())

    story.append(Paragraph("2.5 Modélisation UML des besoins", s['h2']))
    story.append(Paragraph(
        "Les cinq diagrammes suivants formalisent les interactions entre les acteurs et le système, tels qu'ils sont réellement implémentés dans l'application. "
        "Les fichiers sources PlantUML correspondants sont conservés dans le dépôt du projet (dossier assets/uml/).",
        s['body']
    ))

    story.append(fig_block(s, "assets/uml/fig2_1_use_case.png", 162, 113, "Figure 2.1 : Diagramme de cas d'utilisation du système"))
    story.append(Paragraph(
        "Le diagramme de cas d'utilisation distingue clairement les opérations accessibles au touriste de celles réservées au guide. "
        "La consultation des fiches inclut le calcul de distance par Haversine ; la réservation inclut la validation du formulaire FormState et le choix du paiement, "
        "avec le choix d'un guide local comme extension facultative. Côté guide, la validation d'un billet inclut systématiquement le contrôle anti-rejeu côté serveur.",
        s['body']
    ))
    story.append(PageBreak())

    story.append(fig_block(s, "assets/uml/fig2_2_seq_reservation.png", 162, 105, "Figure 2.2 : Diagramme de séquence — Réservation et affichage du billet QR Code"))
    story.append(Paragraph(
        "Ce diagramme décrit la création d'une réservation. Après validation locale du formulaire et génération du code ZIG-xxxxx, le service Flutter envoie une requête POST /api/reservations. "
        "Si le réseau est indisponible ou si le délai de 4 secondes expire, le fragment alt montre que la réservation reste tout de même sauvegardée dans SharedPreferences afin que le billet puisse être affiché.",
        s['body']
    ))

    story.append(fig_block(s, "assets/uml/fig2_3_seq_validation_guide.png", 162, 100, "Figure 2.3 : Diagramme de séquence — Validation d'un billet par le guide et contrôle anti-rejeu"))
    story.append(Paragraph(
        "Lors du contrôle sur site, le guide ouvre l'espace guide via le PIN local (2026) et saisit la référence du billet. "
        "La requête PUT /api/reservations/{code}/statut demande le passage à l'état EFFECTUEE. Si le billet possède déjà ce statut en base, le serveur lève ReservationAlreadyUsedException et renvoie un code HTTP 409 Conflict.",
        s['body']
    ))
    story.append(PageBreak())

    story.append(fig_block(s, "assets/uml/fig2_4_activites_reservation.png", 118, 142, "Figure 2.4 : Diagramme d'activités — Parcours complet de réservation"))
    story.append(Paragraph(
        "Le diagramme d'activités met en évidence la boucle de validation FormState, le calcul du montant incluant le tarif journalier éventuel du guide "
        "et l'aiguillage entre paiement mobile simulé (statut CONFIRMEE) et règlement sur place (statut EN_ATTENTE).",
        s['body']
    ))
    story.append(PageBreak())

    story.append(fig_block(s, "assets/uml/fig2_5_etats_reservation.png", 155, 87, "Figure 2.5 : Diagramme d'états-transitions d'une réservation"))
    story.append(Paragraph(
        "Une réservation évolue parmi quatre états exactement : EN_ATTENTE, CONFIRMEE, EFFECTUEE et ANNULEE. "
        "Les états EFFECTUEE et ANNULEE sont terminaux : une réservation annulée ne peut plus être validée (HTTP 400) et un billet déjà effectué ne peut plus être revalidé (HTTP 409).",
        s['body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 3
    # =========================================================================
    story.append(Paragraph("Chapitre 3 : Conception du système", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    story.append(Paragraph("3.1 Architecture logicielle 3-tiers", s['h2']))
    story.append(Paragraph(
        "Le système repose sur une architecture 3-tiers qui sépare nettement la présentation, le traitement métier et le stockage des données [1]. "
        "La couche présentation est assurée par l'application Flutter (Android et Web), qui gère l'affichage Material 3, la géolocalisation et le cache local SharedPreferences. "
        "La couche métier est portée par l'API REST Spring Boot 3.2.5 (ms-patrimoine), qui expose les ressources JSON et applique les règles de validation et de sécurité. "
        "La couche données repose sur MySQL 8 hébergé chez Aiven.",
        s['body']
    ))
    story.append(Paragraph(
        "Ce découplage permet de modifier l'interface mobile ou Web sans toucher au schéma relationnel, tout en autorisant plusieurs types de clients à consommer les mêmes routes REST.",
        s['body']
    ))

    story.append(Paragraph("3.2 Diagramme de composants", s['h2']))
    story.append(fig_block(s, "assets/uml/fig3_1_composants.png", 162, 95, "Figure 3.1 : Diagramme de composants du système distribué"))
    story.append(Paragraph(
        "Côté Flutter, les écrans s'appuient sur cinq services spécialisés (PatrimoineService, ReservationService, AuthService, FavoritesService et LocationService) "
        "qui orchestrent les appels HTTP et le repli sur SharedPreferences. Côté Spring Boot, PatrimoineController délègue ses traitements à PatrimoineServiceImpl et au mapper MapStruct ; "
        "les trois contrôleurs mobiles (ReservationMobileController, AuthMobileController et AvisMobileController) s'appuient directement sur leurs repositories JPA et sur GlobalExceptionHandler.",
        s['body']
    ))
    story.append(PageBreak())

    story.append(Paragraph("3.3 Diagramme de packages", s['h2']))
    story.append(fig_block(s, "assets/uml/fig3_2_packages.png", 160, 92, "Figure 3.2 : Diagramme de packages (Flutter et Spring Boot)"))
    story.append(Paragraph("Tableau 6 : Organisation réelle des packages frontend et backend", s['t_title']))
    story.append(make_table(s, ["Couche", "Packages", "Responsabilité principale"], PKG_ROWS, [30*mm, 54*mm, 86*mm]))

    story.append(Paragraph("3.4 Diagramme de déploiement", s['h2']))
    story.append(fig_block(s, "assets/uml/fig3_3_deploiement.png", 162, 90, "Figure 3.3 : Diagramme de déploiement sur Render et Aiven"))
    story.append(Paragraph(
        "En production, le projet s'appuie sur deux services Docker hébergés sur Render et une base de données managée sur Aiven. "
        "Le service casamance-frontend exécute Nginx Alpine pour servir l'application Flutter Web et relayer les appels /api/ vers le backend avec l'option proxy_ssl_server_name on (SNI). "
        "Le service casamance-backend exécute l'archive ms-patrimoine.jar dans une image JRE 21 Alpine sous un utilisateur non-root, et communique en JDBC sécurisé SSL avec MySQL 8 sur Aiven. "
        "L'application Android interroge directement l'URL HTTPS du backend.",
        s['body']
    ))
    story.append(PageBreak())

    story.append(Paragraph("3.5 Diagramme de classes métier", s['h2']))
    story.append(fig_block(s, "assets/uml/fig3_4_classes.png", 162, 110, "Figure 3.4 : Diagramme de classes métier (entités JPA et références logiques)"))
    story.append(Paragraph(
        "Le schéma relationnel comprend cinq entités JPA : Patrimoine (sites touristiques et coordonnées GPS), ReservationMobile (réservations, montants, mode de paiement, statut et code unique), "
        "AvisMobile (notes et commentaires), UtilisateurBdd et CompteMobile (comptes utilisateurs et guides avec hachage BCrypt). "
        "Les liaisons entre Patrimoine, ReservationMobile et AvisMobile sont assurées par l'identifiant patrimoineId afin de garder une sérialisation JSON simple pour le cache hors ligne. "
        "Le tarif d'entrée unitaire est actuellement porté par le modèle Flutter Patrimoine (ApiConfig) ; son intégration en colonne MySQL figure dans les perspectives.",
        s['body']
    ))

    story.append(Paragraph("3.6 Diagramme d'objets", s['h2']))
    story.append(fig_block(s, "assets/uml/fig3_5_objets.png", 156, 68, "Figure 3.5 : Diagramme d'objets — Validation d'une visite à l'Île de Carabane"))
    story.append(Paragraph(
        "Cet exemple instancie le modèle pour une réservation de deux personnes à l'Île Historique de Carabane (id 4, tarif d'entrée 3 000 FCFA/personne) "
        "accompagnée du guide Mamadou Lamine Diedhiou (10 000 FCFA), soit un montant total de 16 000 FCFA payé par Wave, après validation par le guide (statut EFFECTUEE).",
        s['body']
    ))
    story.append(PageBreak())

    story.append(Paragraph("3.7 Patrons de conception appliqués et justifiés", s['h2']))
    story.append(Paragraph(
        "Plusieurs patrons de conception classiques [4] structurent le code source pour améliorer sa lisibilité et sa testabilité.",
        s['body']
    ))
    story.append(Paragraph("Tableau 7 : Patrons de conception appliqués dans le projet", s['t_title']))
    story.append(make_table(s, ["Patron", "Catégorie", "Application réelle dans le projet"], PATTERN_ROWS, [34*mm, 28*mm, 108*mm]))
    story.append(PageBreak())

    # =========================================================================
    # CHAPITRE 4
    # =========================================================================
    story.append(Paragraph("Chapitre 4 : Implémentation et test fonctionnel", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    story.append(Paragraph("4.1 Outils et technologies utilisés", s['h2']))
    story.append(Paragraph(
        "Le frontend a été développé avec Flutter 3 et Dart 3 sous Visual Studio Code, en intégrant les bibliothèques http, shared_preferences, intl, qr_flutter, "
        "flutter_map, latlong2, geolocator et google_fonts. Le backend repose sur Spring Boot 3.2.5, Java 21 OpenJDK, Maven, Spring Data JPA, Lombok, MapStruct et spring-security-crypto. "
        "La base de données utilise MySQL 8 (localement puis sur Aiven Cloud). La conteneurisation s'appuie sur Docker Engine et Nginx Alpine, et le suivi de versions sur Git et GitHub.",
        s['body']
    ))

    story.append(Paragraph("4.2 Développement de la solution et captures de l'application", s['h2']))
    story.append(Paragraph(
        "L'application a été développée de façon modulaire afin de couvrir l'ensemble du parcours utilisateur, sur smartphone comme sur ordinateur. "
        "Les figures 4.1 à 4.4 présentent des captures réelles réalisées directement sur la version déployée en ligne (casamance-frontend.onrender.com).",
        s['body']
    ))

    # Captures 4.1 : Accueil + Catalogue mobile
    if os.path.exists("assets/screenshots_real/01_accueil_mobile.png") and os.path.exists("assets/screenshots_real/02_catalogue_mobile.png"):
        t_cap1 = Table([
            [RLImage("assets/screenshots_real/01_accueil_mobile.png", width=66*mm, height=142*mm),
             RLImage("assets/screenshots_real/02_catalogue_mobile.png", width=66*mm, height=142*mm)]
        ], colWidths=[85*mm, 85*mm])
        t_cap1.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER')]))
        story.append(KeepTogether([
            t_cap1,
            Paragraph("Figure 4.1 : Captures mobiles — Écran d'accueil (à gauche) et catalogue filtrable des sites (à droite)", s['caption']),
        ]))
    story.append(PageBreak())

    # Captures 4.2 : Fiche détail + Formulaire réservation
    if os.path.exists("assets/screenshots_real/03_detail_site_mobile.png") and os.path.exists("assets/screenshots_real/04_formulaire_reservation.png"):
        t_cap2 = Table([
            [RLImage("assets/screenshots_real/03_detail_site_mobile.png", width=66*mm, height=142*mm),
             RLImage("assets/screenshots_real/04_formulaire_reservation.png", width=66*mm, height=142*mm)]
        ], colWidths=[85*mm, 85*mm])
        t_cap2.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER')]))
        story.append(KeepTogether([
            t_cap2,
            Paragraph("Figure 4.2 : Captures mobiles — Fiche détaillée d'un site (à gauche) et formulaire de réservation FormState (à droite)", s['caption']),
        ]))
    story.append(PageBreak())

    # Captures 4.3 (Espace Guide) + 4.4 (Desktop)
    if os.path.exists("assets/screenshots_real/05_espace_guide.png"):
        t_g = Table([
            [RLImage("assets/screenshots_real/05_espace_guide.png", width=56*mm, height=120*mm),
             Paragraph(
                 "<b>Espace guide opérationnel :</b> accessible depuis l'onglet Réservations après saisie du code PIN de démonstration (2026), "
                 "ce tableau de bord affiche le nombre total de visites, les visites à venir, les visites effectuées ainsi que la traçabilité de la caisse espèces. "
                 "Le bouton « Contrôler &amp; Valider un Billet QR » ouvre la saisie de référence (ex. ZIG-32005) qui déclenche la validation avec contrôle anti-rejeu côté serveur.",
                 s['body']
             )]
        ], colWidths=[66*mm, 104*mm])
        t_g.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('ALIGN', (0, 0), (0, 0), 'CENTER')]))
        story.append(KeepTogether([
            t_g,
            Paragraph("Figure 4.3 : Capture mobile — Espace guide, validation de billet et suivi de caisse", s['caption']),
        ]))

    if os.path.exists("assets/screenshots_real/06_accueil_desktop.png"):
        story.append(fig_block(s, "assets/screenshots_real/06_accueil_desktop.png", 156, 97,
                               "Figure 4.4 : Capture desktop — Adaptation responsive de l'interface Flutter Web (1280×800)"))
    story.append(PageBreak())

    # =========================================================================
    # 4.3 ALGORITHMES CLÉS
    # =========================================================================
    story.append(Paragraph("4.3 Description des algorithmes clés", s['h2']))
    story.append(Paragraph(
        "<b>1. Calcul géodésique de Haversine.</b> Implémenté dans LocationService.calculerDistanceKm() (lib/features_colle/map/location_service.dart), "
        "cet algorithme calcule la distance orthodromique en kilomètres entre deux coordonnées GPS sur une sphère terrestre de rayon moyen R = 6 371 km [7]. "
        "Il sert à afficher la distance depuis Ziguinchor sur les fiches détaillées, à trier les sites sur la carte interactive et à servir de repli lorsque le service d'itinéraire routier OSRM est injoignable.",
        s['body']
    ))
    story.append(code_box(s,
        "Entrées : lat1, lon1 (origine) ; lat2, lon2 (site) en degrés ; R = 6371.0 km\n"
        "1. dLat = rad(lat2 - lat1) ; dLon = rad(lon2 - lon1)\n"
        "2. a = sin²(dLat / 2) + cos(rad(lat1)) * cos(rad(lat2)) * sin²(dLon / 2)\n"
        "3. c = 2 * atan2(sqrt(a), sqrt(1 - a))\n"
        "4. Retourner arrondi(R * c, 2 décimales)   // Complexité : O(1)"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>2. Billet QR Code et contrôle anti-rejeu.</b> À la création de la réservation, l'application génère une référence au format ZIG-xxxxx "
        "(contrainte unique en base MySQL) et affiche un QR Code via QrImageView(data: reservation.codeReservation). "
        "Lorsque le guide valide ce code sur PUT /api/reservations/{code}/statut avec le statut EFFECTUEE, le backend vérifie l'état actuel en base : "
        "si le billet est introuvable, une erreur 404 est retournée ; s'il est déjà au statut EFFECTUEE, une exception ReservationAlreadyUsedException renvoie HTTP 409 Conflict ; "
        "s'il est annulé, une erreur 400 est renvoyée ; dans le cas valide, son statut passe à EFFECTUEE.",
        s['body']
    ))

    story.append(Paragraph("4.4 Gestion des exceptions, sécurité et résilience réseau", s['h2']))
    story.append(Paragraph(
        "Côté Flutter, chaque appel HTTP est encadré par un bloc try/catch et un délai maximal (.timeout() de 2 à 4 secondes). "
        "En cas de coupure ou d'indisponibilité du serveur, les services basculent automatiquement sur les données locales mémorisées dans SharedPreferences "
        "(favoris, réservations, session) et sur le jeu de données embarqué ApiConfig.sitesCasamance pour le catalogue.",
        s['body']
    ))
    story.append(Paragraph(
        "Côté Spring Boot, un gestionnaire global annoté @RestControllerAdvice (GlobalExceptionHandler) intercepte les exceptions métier "
        "ResourceNotFoundException (404), ReservationAlreadyUsedException (409) et BadRequestException (400) afin de renvoyer une réponse JSON structurée "
        "(horodatage, statut, code d'erreur, message) sans exposer de pile d'exécution. "
        "Sur le plan de la sécurité, les mots de passe des tables utilisateurs et comptes_mobile sont hachés avec BCrypt et exclus des réponses de /api/auth/login et /api/auth/users.",
        s['body']
    ))

    story.append(Paragraph("4.5 Tests unitaires, d'intégration et fonctionnels", s['h2']))
    story.append(Paragraph(
        "L'ensemble des tests automatisés backend et frontend ainsi que l'analyse statique ont été exécutés sur la version finale du code source. "
        "Le tableau 8 présente les résultats effectivement obtenus.",
        s['body']
    ))
    story.append(Paragraph("Tableau 8 : Synthèse des tests automatisés et de l'analyse statique exécutés", s['t_title']))
    story.append(make_table(s, ["Couche", "Suite / Commande", "Volume", "Périmètre vérifié", "Résultat"], TESTS_AUTO_ROWS, [28*mm, 34*mm, 17*mm, 67*mm, 24*mm]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Tableau 9 : Scénarios fonctionnels vérifiés sur l'application", s['t_title']))
    story.append(make_table(s, ["Réf.", "Scénario", "Comportement attendu", "Constat"], TESTS_FONC_ROWS, [14*mm, 40*mm, 66*mm, 50*mm]))
    story.append(PageBreak())

    # =========================================================================
    # CONCLUSION GÉNÉRALE
    # =========================================================================
    story.append(Paragraph("Conclusion générale", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    story.append(Paragraph("1. Bilan", s['h2']))
    story.append(Paragraph(
        "Ce projet opérationnel nous a permis de concevoir, d'implémenter et de déployer en ligne une plateforme mobile et Web dédiée à la découverte "
        "et à la réservation de visites touristiques en Casamance. Les objectifs fixés en introduction ont été atteints : architecture 3-tiers découplée, "
        "interface Flutter responsive, calcul de distance par Haversine, mode hors ligne via SharedPreferences, billetterie QR Code, espace guide avec contrôle anti-rejeu serveur (HTTP 409) "
        "et validation par 21 tests automatisés (10 tests JUnit/Mockito et 11 tests Flutter) ainsi qu'une analyse statique sans erreur.",
        s['body']
    ))

    story.append(Paragraph("2. Difficultés rencontrées", s['h2']))
    story.append(Paragraph(
        "Trois difficultés principales ont marqué la réalisation. Premièrement, la synchronisation entre le cache local SharedPreferences et MySQL en cas de coupure réseau "
        "a demandé une gestion soignée des timeouts et des fusions locales. Deuxièmement, l'adaptation d'une même base Flutter entre smartphone et écran de bureau a nécessité plusieurs ajustements de mise en page. "
        "Troisièmement, le déploiement sur Render couplé à Aiven MySQL a exigé un réglage précis du proxy Nginx (directive proxy_ssl_server_name on) et de la chaîne JDBC SSL.",
        s['body']
    ))

    story.append(Paragraph("3. Limites de la solution actuelle", s['h2']))
    story.append(Paragraph(
        "Par souci de rigueur, plusieurs limites de cette version académique doivent être soulignées : "
        "(1) les paiements Wave et Orange Money sont simulés sans appel aux API marchandes ; "
        "(2) l'accès à l'espace guide repose sur un code PIN local (2026) et non sur une authentification JWT par rôle ; "
        "(3) le guide saisit la référence du billet au clavier, aucun module de lecture caméra QR n'étant encore intégré ; "
        "(4) les tarifs d'entrée sont définis dans le client Flutter plutôt que dans la table patrimoines, et trois contrôleurs secondaires appellent directement leurs repositories sans couche service intermédiaire ; "
        "(5) l'hébergement gratuit Render induit un temps de réveil à froid après inactivité.",
        s['body']
    ))

    story.append(Paragraph("4. Perspectives", s['h2']))
    story.append(Paragraph(
        "À court terme, la plateforme pourra être complétée par l'authentification JWT avec contrôle d'accès par rôle, l'intégration d'un scanner caméra (mobile_scanner) dans l'espace guide, "
        "le stockage des tarifs en base MySQL et le branchement des API marchandes réelles Wave et Orange Money avec webhooks. "
        "À moyen terme, un audioguide multilingue (diola, wolof, français, anglais) et une interface d'administration Web enrichiront l'outil pour les acteurs locaux du tourisme.",
        s['body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # BIBLIOGRAPHIE ET ANNEXES
    # =========================================================================
    story.append(Paragraph("Bibliographie et annexes", s['h1']))
    story.append(HRFlowable(width="100%", thickness=1.2, color=C_GREEN, spaceAfter=8))

    story.append(Paragraph("Bibliographie", s['h2']))
    biblio = [
        "[1] Sommerville, I. (2016). <i>Software Engineering</i> (10e éd.). Pearson Education.",
        "[2] Pressman, R. S., &amp; Maxim, B. R. (2020). <i>Software Engineering: A Practitioner's Approach</i> (9e éd.). McGraw-Hill.",
        "[3] Martin, R. C. (2008). <i>Clean Code: A Handbook of Agile Software Craftsmanship</i>. Prentice Hall.",
        "[4] Gamma, E., Helm, R., Johnson, R., &amp; Vlissides, J. (1994). <i>Design Patterns: Elements of Reusable Object-Oriented Software</i>. Addison-Wesley.",
        "[5] Schwaber, K., &amp; Sutherland, J. (2020). <i>The Scrum Guide</i>. https://scrumguides.org",
        "[6] ISO/IEC. (2011). <i>ISO/IEC 25010:2011 — Systems and software Quality Requirements and Evaluation (SQuaRE)</i>.",
        "[7] Sinnott, R. W. (1984). Virtues of the Haversine. <i>Sky and Telescope</i>, 68(2), 159.",
        "[8] Google. <i>Flutter &amp; Dart Documentation</i>. https://docs.flutter.dev (consulté en novembre 2026).",
        "[9] VMware / Broadcom. <i>Spring Boot 3 Reference Documentation</i>. https://docs.spring.io/spring-boot/ (consulté en novembre 2026).",
        "[10] Oracle. <i>MySQL 8.0 Reference Manual</i>. https://dev.mysql.com/doc/ (consulté en novembre 2026).",
    ]
    for b in biblio:
        story.append(Paragraph(b, ParagraphStyle('Bib', parent=s['body'], fontSize=9.5, leading=13, spaceAfter=3)))

    story.append(Spacer(1, 6))
    story.append(Paragraph("Annexe A : Synthèse du déploiement Cloud (Render et Aiven)", s['h2']))
    story.append(Paragraph(
        "Le backend ms-patrimoine est compilé via un Dockerfile multi-étapes (image Maven/JDK 21 Alpine puis exécution sous JRE 21 Alpine avec utilisateur non-root appuser). "
        "Les paramètres sensibles (URL JDBC SSL Aiven, identifiant et mot de passe MySQL) sont fournis par variables d'environnement sur Render. "
        "Le frontend Flutter Web est servi par un second conteneur Docker basé sur Nginx Alpine configuré pour le routage SPA et le proxy /api/ avec SNI activé.",
        s['body']
    ))

    story.append(Paragraph("Annexe B : Extrait réel du contrôle anti-rejeu (ReservationMobileController.java)", s['h2']))
    story.append(code_box(s,
        '@PutMapping("/{code}/statut")\n'
        'public ResponseEntity<ReservationMobile> updateStatut(\n'
        '        @PathVariable("code") String code,\n'
        '        @RequestBody Map<String, String> payload) {\n'
        '    ReservationMobile res = reservationRepository.findByCodeReservation(code)\n'
        '            .orElseThrow(() -> new ResourceNotFoundException("Billet introuvable : " + code));\n'
        '    String nouveauStatut = payload.getOrDefault("statut", "").trim().toUpperCase();\n'
        '    if (nouveauStatut.isEmpty() || !STATUTS_VALIDES.contains(nouveauStatut)) {\n'
        '        throw new BadRequestException("Statut de réservation invalide : " + nouveauStatut);\n'
        '    }\n'
        '    if ("EFFECTUEE".equalsIgnoreCase(res.getStatut()) && "EFFECTUEE".equals(nouveauStatut)) {\n'
        '        throw new ReservationAlreadyUsedException(\n'
        '                "Ce billet a déjà été validé (contrôle anti-rejeu) : " + code);\n'
        '    }\n'
        '    res.setStatut(nouveauStatut);\n'
        '    return ResponseEntity.ok(reservationRepository.save(res));\n'
        '}'
    ))

    return story


def generate_pdf(output_path):
    s = get_styles()
    doc1 = SimpleDocTemplate("temp_pass1.pdf", pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=20*mm, bottomMargin=22*mm)
    doc1.build(create_pdf_story(s), canvasmaker=SoberAcademicCanvas)

    reader = pypdf.PdfReader("temp_pass1.pdf")
    markers = {
        'remerciements': 'Remerciements',
        'resume': 'Résumé technique',
        'glossaire': 'Glossaire et sigles',
        'intro': '1. Contexte du projet',
        'chap1': 'Chapitre 1 : Gestion de projet',
        'sec12': '1.2 Méthodologie Agile Scrum',
        'sec13': '1.3 Qualité exigée',
        'sec14': '1.4 Justification des choix',
        'sec15': '1.5 Répartition des rôles',
        'chap2': 'Chapitre 2 : Spécification et analyse',
        'sec22': '2.2 Acteurs, User Stories',
        'sec23': '2.3 Spécification des besoins fonctionnels',
        'sec24': '2.4 Spécification des besoins non fonctionnels',
        'sec25': '2.5 Modélisation UML des besoins',
        'f21': 'Figure 2.1 :',
        'f22': 'Figure 2.2 :',
        'f23': 'Figure 2.3 :',
        'f24': 'Figure 2.4 :',
        'f25': 'Figure 2.5 :',
        'chap3': 'Chapitre 3 : Conception du système',
        'sec32': '3.2 Diagramme de composants',
        'f31': 'Figure 3.1 :',
        'sec33': '3.3 Diagramme de packages',
        'f32': 'Figure 3.2 :',
        'sec34': '3.4 Diagramme de déploiement',
        'f33': 'Figure 3.3 :',
        'sec35': '3.5 Diagramme de classes',
        'f34': 'Figure 3.4 :',
        'sec36': '3.6 Diagramme d\'objets',
        'f35': 'Figure 3.5 :',
        'sec37': '3.7 Patrons de conception',
        'chap4': 'Chapitre 4 : Implémentation et test',
        'sec42': '4.2 Développement de la solution',
        'f41': 'Figure 4.1 :',
        'f42': 'Figure 4.2 :',
        'f43': 'Figure 4.3 :',
        'f44': 'Figure 4.4 :',
        'sec43': '4.3 Description des algorithmes',
        'sec44': '4.4 Gestion des exceptions',
        'sec45': '4.5 Tests unitaires',
        't9': 'Tableau 9 :',
        'conclusion': 'Conclusion générale',
        'biblio': 'Bibliographie et annexes',
    }
    page_map = {}
    prelim_keys = {'remerciements', 'resume', 'glossaire'}
    # Les pages 0=garde, 1=remerciements, 2=resume, 3=glossaire, 4=sommaire, 5=listes figures/tableaux
    for idx, page in enumerate(reader.pages):
        txt = page.extract_text() or ""
        # Numéro affiché = idx (puisque page de garde non numérotée et page 2 = Page 1)
        displayed_num = idx
        if idx in (1, 2, 3):
            for k in prelim_keys:
                if k not in page_map and markers[k] in txt:
                    page_map[k] = displayed_num
        elif idx >= 6:
            for k, q in markers.items():
                if k not in prelim_keys and k not in page_map and q in txt:
                    page_map[k] = displayed_num

    if os.path.exists("temp_pass1.pdf"):
        os.remove("temp_pass1.pdf")

    doc2 = SimpleDocTemplate(output_path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=20*mm, bottomMargin=22*mm)
    doc2.build(create_pdf_story(s, page_map), canvasmaker=SoberAcademicCanvas)
    n_pages = len(pypdf.PdfReader(output_path).pages)
    print(f"[OK] PDF final généré ({n_pages} pages, dont {n_pages-1} numérotées) : {output_path}")


# =============================================================================
# GÉNÉRATEUR WORD (.DOCX) ÉDITABLE — MÊME CHARTE NOIR ET VERT FONCÉ
# =============================================================================
def shade_cell(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_docx_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = DPt(10)
    p.paragraph_format.space_after = DPt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = DPt(15)
    r.font.bold = True
    r.font.color.rgb = DOCX_GREEN
    # Filet inférieur vert discret
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="145C42"/></w:pBdr>')
    pPr.append(pBdr)
    return p


def add_docx_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = DPt(9)
    p.paragraph_format.space_after = DPt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = DPt(12)
    r.font.bold = True
    r.font.color.rgb = DOCX_GREEN
    return p


def add_docx_body(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = DPt(5)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = DPt(11)
    r.font.color.rgb = DOCX_BLACK
    return p


def add_docx_table(doc, title, headers, rows):
    pt = doc.add_paragraph()
    pt.paragraph_format.space_before = DPt(6)
    pt.paragraph_format.space_after = DPt(3)
    pt.paragraph_format.keep_with_next = True
    rt = pt.add_run(title)
    rt.font.name = "Times New Roman"
    rt.font.size = DPt(10)
    rt.font.bold = True
    rt.font.color.rgb = DOCX_GREEN

    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c_idx, h in enumerate(headers):
        cell = t.rows[0].cells[c_idx]
        shade_cell(cell, "145C42")
        r = cell.paragraphs[0].add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = DPt(9.5)
        r.font.bold = True
        r.font.color.rgb = DRGB(0xFF, 0xFF, 0xFF)

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = t.rows[r_idx + 1].cells[c_idx]
            if r_idx % 2 == 1:
                shade_cell(cell, "F4F8F6")
            r = cell.paragraphs[0].add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = DPt(9.5)
            r.font.color.rgb = DOCX_BLACK


def add_docx_fig(doc, path, caption, width_in=5.8):
    if not os.path.exists(path):
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = DPt(6)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=DInches(width_in))
    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = DPt(8)
    rc = pc.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = DPt(9.5)
    rc.font.italic = True
    rc.font.color.rgb = DOCX_BLACK


def generate_docx(output_path):
    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = DInches(0.8)
        sec.bottom_margin = DInches(0.8)
        sec.left_margin = DInches(0.8)
        sec.right_margin = DInches(0.8)

    # Page de garde
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("UNIVERSITÉ ASSANE SECK DE ZIGUINCHOR")
    r.font.name = "Times New Roman"
    r.font.size = DPt(16)
    r.font.bold = True
    r.font.color.rgb = DOCX_GREEN

    if os.path.exists("assets/images/logo_uasz.jpeg"):
        pl = doc.add_paragraph()
        pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pl.add_run().add_picture("assets/images/logo_uasz.jpeg", width=DInches(1.1))

    for line in [
        "UFR DES SCIENCES ET TECHNOLOGIES",
        "Département Informatique",
        "Licence en Ingénierie Informatique (Génie Logiciel)",
        "-----------------------------------------------------",
        "Projet opérationnel",
        "Projet : Conception et implémentation d'une application mobile et web de découverte et de réservation de visites touristiques et culturelles en Casamance",
    ]:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rm = pm.add_run(line)
        rm.font.name = "Times New Roman"
        rm.font.size = DPt(12)
        rm.font.bold = True
        rm.font.color.rgb = DOCX_BLACK

    tb = doc.add_table(rows=1, cols=2)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    tb.rows[0].cells[0].paragraphs[0].add_run("Présenté et soutenu par :\n- 202300489 Collé SYLL\n- 202300488 Ndeye Thiamba FAYE").font.name = "Times New Roman"
    tb.rows[0].cells[1].paragraphs[0].add_run("Encadrant :\nM. Lamine FATY\nEnseignant-Chercheur, UASZ").font.name = "Times New Roman"

    pa = doc.add_paragraph("\n\nAnnée universitaire : 2025-2026")
    pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pa.runs[0].font.bold = True
    pa.runs[0].font.name = "Times New Roman"
    doc.add_page_break()

    # Remerciements
    add_docx_h1(doc, "Remerciements")
    add_docx_body(doc, "Au terme de ce projet opérationnel de Licence en Ingénierie Informatique à l'Université Assane Seck de Ziguinchor (UASZ), nous rendons grâce à Dieu Tout-Puissant de nous avoir accordé la santé, la force et la persévérance nécessaires pour mener ce travail à son terme.")
    add_docx_body(doc, "Nous adressons nos remerciements les plus chaleureux et notre profonde reconnaissance à nos familles respectives, en particulier à nos parents, pour leur amour, leurs sacrifices, leur soutien moral et financier indéfectible.")
    add_docx_body(doc, "Nous remercions également notre encadrant, Monsieur Lamine FATY, Enseignant-Chercheur au Département Informatique de l'UASZ, pour sa disponibilité et ses orientations tout au long de la réalisation de ce projet, ainsi que l'ensemble du corps professoral du Département Informatique et de l'UFR Sciences et Technologies.")
    add_docx_body(doc, "Enfin, nous exprimons notre gratitude à nos camarades de promotion et à toutes les personnes qui ont contribué par leur soutien à l'aboutissement de ce travail.")
    doc.add_page_break()

    # Résumé
    add_docx_h1(doc, "Résumé technique")
    add_docx_body(doc, "Contexte. La Casamance possède un patrimoine culturel, historique et naturel riche, mais sa valorisation reste freinée par la dispersion de l'information, l'instabilité de la connectivité mobile dans certaines zones et une gestion manuelle des réservations.")
    add_docx_body(doc, "Mission principale. Concevoir et implémenter une application multiplateforme (Android et Web) de découverte géolocalisée des sites touristiques casamançais, de réservation avec paiement mobile simulé (Wave/OM) ou règlement sur place, d'émission de billets QR Code et de validation par les guides.")
    add_docx_body(doc, "Stack technique. Architecture 3-tiers : Flutter 3 (Dart 3, Material 3, SharedPreferences), API REST Spring Boot 3.2.5 (Java 21, BCrypt, @RestControllerAdvice, contrôle anti-rejeu HTTP 409) et MySQL 8 sur Aiven Cloud, déployés par conteneurs Docker sur Render avec Nginx Alpine.")
    add_docx_body(doc, "Méthode de gestion de projet. Démarche itérative Agile Scrum, gestion collaborative sur Git (4 branches, 49 commits) et suivi régulier avec l'encadrant.")
    doc.add_page_break()

    # Glossaire
    add_docx_h1(doc, "Glossaire et sigles")
    add_docx_table(doc, "Tableau 1 : Glossaire des sigles et termes techniques", ["Sigle / Terme", "Signification"], GLOSSAIRE_ROWS)
    doc.add_page_break()

    # Introduction
    add_docx_h1(doc, "Introduction")
    add_docx_h2(doc, "1. Contexte du projet")
    add_docx_body(doc, "La région naturelle de Casamance dispose d'un patrimoine historique et naturel remarquable, mais la dispersion des informations, les réservations manuelles et les coupures réseau compliquent l'accès aux visites. La généralisation des smartphones et du paiement mobile (Wave, Orange Money) offre une opportunité concrète de digitalisation.")
    add_docx_h2(doc, "2. Problématique technique")
    add_docx_body(doc, "Comment bâtir une architecture logicielle distribuée (mobile et Web), découplée et sécurisée, capable de maintenir la consultation hors ligne, d'empêcher la double validation d'un billet QR Code et de concilier paiement mobile simulé et règlement sur place ?")
    add_docx_h2(doc, "3. Objectifs et annonce du plan")
    add_docx_body(doc, "Ce rapport présente la gestion de projet (Chapitre 1), la spécification et la modélisation UML (Chapitre 2), la conception 3-tiers (Chapitre 3) ainsi que l'implémentation, les captures réelles et les résultats des tests (Chapitre 4).")
    doc.add_page_break()

    # Chapitre 1
    add_docx_h1(doc, "Chapitre 1 : Gestion de projet et approche méthodologique")
    add_docx_h2(doc, "1.1 Contexte technique et méthodologie")
    add_docx_body(doc, "Le projet répond aux contraintes d'hétérogénéité des terminaux, de résilience hors ligne et d'intégrité des réservations. Il a été conduit selon une approche itérative inspirée d'Agile Scrum avec gestion Git multi-branches (colle-dev, thiamba-dev, develop, main), norme ISO/IEC 25010, sound null safety et analyse statique flutter analyze sans erreur.")
    add_docx_h2(doc, "1.2 Justification des choix technologiques")
    add_docx_table(doc, "Tableau 2 : Justification des choix technologiques", ["Domaine", "Choix retenu", "Alternatives écartées", "Justification technique"], TECH_ROWS)
    add_docx_h2(doc, "1.3 Répartition des rôles et matrice RACI")
    add_docx_table(doc, "Tableau 3 : Matrice RACI de répartition des responsabilités", ["Activité / Module", "Collé SYLL", "Ndeye Thiamba FAYE", "Encadrant (M. FATY)"], RACI_ROWS)
    doc.add_page_break()

    # Chapitre 2
    add_docx_h1(doc, "Chapitre 2 : Spécification et analyse des besoins")
    add_docx_h2(doc, "2.1 Recueil des besoins, acteurs et User Stories")
    add_docx_body(doc, "Les besoins ont été recueillis à partir de l'observation du secteur touristique casamançais, de l'analyse de l'existant et des réunions avec l'encadrant. Deux acteurs interagissent dans l'application : le Touriste et le Guide touristique.")
    add_docx_table(doc, "Tableau 4 : Synthèse des User Stories et critères d'acceptation (Gherkin)", ["ID", "Acteur", "User Story", "Critère d'acceptation (Gherkin)"], US_ROWS)
    add_docx_table(doc, "Tableau 5 : Spécification des modules fonctionnels (F1 à F6)", ["Code", "Module fonctionnel", "Description détaillée"], FUNC_ROWS)
    add_docx_h2(doc, "2.2 Modélisation UML des besoins")
    add_docx_fig(doc, "assets/uml/fig2_1_use_case.png", "Figure 2.1 : Diagramme de cas d'utilisation du système")
    add_docx_fig(doc, "assets/uml/fig2_2_seq_reservation.png", "Figure 2.2 : Diagramme de séquence — Réservation et affichage du billet QR Code")
    add_docx_fig(doc, "assets/uml/fig2_3_seq_validation_guide.png", "Figure 2.3 : Diagramme de séquence — Validation d'un billet par le guide et contrôle anti-rejeu")
    add_docx_fig(doc, "assets/uml/fig2_4_activites_reservation.png", "Figure 2.4 : Diagramme d'activités — Parcours complet de réservation", width_in=4.4)
    add_docx_fig(doc, "assets/uml/fig2_5_etats_reservation.png", "Figure 2.5 : Diagramme d'états-transitions d'une réservation")
    doc.add_page_break()

    # Chapitre 3
    add_docx_h1(doc, "Chapitre 3 : Conception du système")
    add_docx_h2(doc, "3.1 Architecture 3-tiers et diagrammes structurels")
    add_docx_body(doc, "Le système suit une architecture 3-tiers séparant la couche présentation (Flutter), la couche métier (API Spring Boot 3.2.5) et la couche données (MySQL 8 sur Aiven).")
    add_docx_fig(doc, "assets/uml/fig3_1_composants.png", "Figure 3.1 : Diagramme de composants du système distribué")
    add_docx_fig(doc, "assets/uml/fig3_2_packages.png", "Figure 3.2 : Diagramme de packages (Flutter et Spring Boot)")
    add_docx_table(doc, "Tableau 6 : Organisation réelle des packages frontend et backend", ["Couche", "Packages", "Responsabilité principale"], PKG_ROWS)
    add_docx_fig(doc, "assets/uml/fig3_3_deploiement.png", "Figure 3.3 : Diagramme de déploiement sur Render et Aiven")
    add_docx_fig(doc, "assets/uml/fig3_4_classes.png", "Figure 3.4 : Diagramme de classes métier (entités JPA et références logiques)")
    add_docx_fig(doc, "assets/uml/fig3_5_objets.png", "Figure 3.5 : Diagramme d'objets — Validation d'une visite à l'Île de Carabane")
    add_docx_table(doc, "Tableau 7 : Patrons de conception appliqués dans le projet", ["Patron", "Catégorie", "Application réelle dans le projet"], PATTERN_ROWS)
    doc.add_page_break()

    # Chapitre 4
    add_docx_h1(doc, "Chapitre 4 : Implémentation et test fonctionnel")
    add_docx_h2(doc, "4.1 Captures réelles de l'application déployée")
    add_docx_fig(doc, "assets/screenshots_real/01_accueil_mobile.png", "Figure 4.1a : Capture mobile — Écran d'accueil", width_in=2.4)
    add_docx_fig(doc, "assets/screenshots_real/02_catalogue_mobile.png", "Figure 4.1b : Capture mobile — Catalogue filtrable des sites", width_in=2.4)
    add_docx_fig(doc, "assets/screenshots_real/03_detail_site_mobile.png", "Figure 4.2a : Capture mobile — Fiche détaillée d'un site", width_in=2.4)
    add_docx_fig(doc, "assets/screenshots_real/04_formulaire_reservation.png", "Figure 4.2b : Capture mobile — Formulaire de réservation FormState", width_in=2.4)
    add_docx_fig(doc, "assets/screenshots_real/05_espace_guide.png", "Figure 4.3 : Capture mobile — Espace guide et suivi de caisse", width_in=2.4)
    add_docx_fig(doc, "assets/screenshots_real/06_accueil_desktop.png", "Figure 4.4 : Capture desktop — Interface Web responsive (1280×800)", width_in=5.8)
    add_docx_h2(doc, "4.2 Algorithmes, gestion des exceptions et résultats des tests")
    add_docx_body(doc, "La distance géodésique est calculée en O(1) par la formule de Haversine dans LocationService.calculerDistanceKm(). Côté serveur, GlobalExceptionHandler (@RestControllerAdvice) renvoie des réponses JSON structurées (400, 404, 409 anti-rejeu). Les mots de passe sont hachés avec BCrypt.")
    add_docx_table(doc, "Tableau 8 : Synthèse des tests automatisés et de l'analyse statique exécutés", ["Couche", "Suite / Commande", "Volume", "Périmètre vérifié", "Résultat"], TESTS_AUTO_ROWS)
    add_docx_table(doc, "Tableau 9 : Scénarios fonctionnels vérifiés sur l'application", ["Réf.", "Scénario", "Comportement attendu", "Constat"], TESTS_FONC_ROWS)
    doc.add_page_break()

    # Conclusion & Biblio
    add_docx_h1(doc, "Conclusion générale")
    add_docx_body(doc, "Bilan : plateforme mobile et Web déployée sur Render et Aiven, validée par 21 tests automatisés et une analyse statique sans erreur.")
    add_docx_body(doc, "Limites actuelles : paiements Wave/OM simulés, code PIN guide local (2026), saisie manuelle de la référence sans scanner caméra, tarifs gérés côté client et démarrage à froid Render.")
    add_docx_body(doc, "Perspectives : authentification JWT par rôle, scanner caméra mobile_scanner, API marchandes Wave/OM, audioguide multilingue (diola, wolof, français, anglais) et interface d'administration Web.")

    add_docx_h1(doc, "Bibliographie et annexes")
    add_docx_body(doc, "[1] Sommerville (2016) ; [2] Pressman & Maxim (2020) ; [3] Martin (2008) ; [4] Gamma et al. (1994) ; [5] Schwaber & Sutherland (2020) ; [6] ISO/IEC 25010:2011 ; [7] Sinnott (1984) ; [8-10] Documentations officielles Flutter, Spring Boot 3 et MySQL 8.")

    doc.save(output_path)
    print(f"[OK] DOCX final généré : {output_path}")


if __name__ == "__main__":
    generate_pdf("Memoire_L3_Informatique_UASZ_Syll_Faye.pdf")
    generate_docx("Memoire_L3_Informatique_UASZ_Syll_Faye.docx")
