"""
Générateur des 10 diagrammes UML fidèles au code source réel du projet.
Charte visuelle stricte : Noir (#111111), Blanc (#FFFFFF) et Vert foncé institutionnel (#145C42).
Génère à la fois les images haute résolution (300 DPI) dans assets/uml/
et les fichiers sources PlantUML (.puml) correspondants.
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch

OUT_DIR = "assets/uml"
os.makedirs(OUT_DIR, exist_ok=True)

# Palette stricte : uniquement noir, blanc, gris neutre discret et vert foncé UASZ
GREEN = "#145C42"
GREEN_TINT = "#EDF5F1"
BLACK = "#111111"
GRAY_TEXT = "#333333"
GRAY_LINE = "#555555"
WHITE = "#FFFFFF"

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'


def save_puml(filename, content):
    with open(os.path.join(OUT_DIR, filename), "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")


def draw_actor(ax, x, y, name):
    ax.add_patch(patches.Circle((x, y + 4), 1.7, ec=BLACK, fc=WHITE, lw=1.5, zorder=4))
    ax.plot([x, x], [y + 2.3, y - 2.3], color=BLACK, lw=1.6, zorder=4)
    ax.plot([x - 2.8, x + 2.8], [y + 0.6, y + 0.6], color=BLACK, lw=1.6, zorder=4)
    ax.plot([x, x - 2.2], [y - 2.3, y - 5.6], color=BLACK, lw=1.6, zorder=4)
    ax.plot([x, x + 2.2], [y - 2.3, y - 5.6], color=BLACK, lw=1.6, zorder=4)
    ax.text(x, y - 7.5, name, ha='center', va='top', fontsize=8.8, fontweight='bold', color=BLACK, zorder=4)


# =============================================================================
# FIGURE 2.1 : DIAGRAMME DE CAS D'UTILISATION
# =============================================================================
def fig2_1_use_case():
    fig, ax = plt.subplots(figsize=(12.5, 8.8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Frontière du système
    ax.add_patch(patches.Rectangle((19, 4), 62, 91, ec=GREEN, fc=WHITE, lw=1.6, zorder=1))
    ax.text(50, 92.2, "Système de découverte et de réservation de visites en Casamance",
            ha='center', va='center', fontsize=10, fontweight='bold', color=GREEN, zorder=2)

    draw_actor(ax, 9, 55, "Touriste")
    draw_actor(ax, 91, 32, "Guide\ntouristique")

    def uc(x, y, text, w=25, h=5.0, tinted=False):
        ax.add_patch(patches.Ellipse((x, y), w, h, ec=GREEN if tinted else BLACK,
                                     fc=GREEN_TINT if tinted else WHITE, lw=1.2, zorder=3))
        ax.text(x, y, text, ha='center', va='center', fontsize=7.6, color=BLACK, zorder=4)

    # Cas du touriste
    uc(35, 85, "S'inscrire / Se connecter", w=23)
    uc(35, 77, "Consulter le catalogue et les fiches", w=25)
    uc(65, 77, "Calculer la distance (Haversine)", w=24, tinted=True)
    uc(35, 69, "Explorer la carte et l'itinéraire", w=24)
    uc(35, 61, "Gérer les favoris (hors ligne)", w=24)
    uc(35, 53, "Publier un avis et une note", w=23)
    uc(35, 44, "Réserver une visite guidée", w=24, tinted=True)
    uc(65, 49, "Valider le formulaire (FormState)", w=24)
    uc(65, 41, "Choisir un guide local", w=22)
    uc(65, 33, "Payer (Wave / OM / Sur place)", w=24)
    uc(35, 33, "Consulter son billet QR Code", w=24)
    uc(35, 25, "Annuler une réservation", w=23)

    # Cas du guide
    uc(65, 22, "Accéder à l'espace guide (PIN)", w=25)
    uc(65, 14, "Rechercher et valider un billet", w=25, tinted=True)
    uc(35, 14, "Contrôler l'anti-rejeu serveur", w=24)
    uc(65, 7, "Consulter les statistiques / caisse", w=25)

    # Associations Touriste
    for uy in [85, 77, 69, 61, 53, 44, 33, 25]:
        ax.plot([11.5, 22.5], [55, uy], color=BLACK, lw=1.0, zorder=2)

    # Associations Guide
    for uy in [22, 14, 7]:
        ax.plot([88.5, 77.5], [32, uy], color=BLACK, lw=1.0, zorder=2)

    def rel(x1, y1, x2, y2, label):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", linestyle="--", color=GRAY_LINE, lw=1.0), zorder=3)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.3, label, ha='center', va='center',
                fontsize=7.0, color=GREEN, fontweight='bold',
                bbox=dict(boxstyle="square,pad=0.12", fc=WHITE, ec="none"), zorder=5)

    rel(47.5, 77, 53.0, 77, "«include»")
    rel(47.0, 45.2, 53.0, 48.5, "«include»")
    rel(54.0, 41.0, 47.0, 43.2, "«extend»")
    rel(47.0, 42.5, 53.0, 34.5, "«include»")
    rel(52.5, 14, 47.0, 14, "«include»")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_1_use_case.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig2_1_use_case.puml", """
@startuml
left to right direction
skinparam monochrome false
skinparam packageBorderColor #145C42
skinparam usecaseBorderColor #111111
skinparam usecaseBackgroundColor #FFFFFF
actor "Touriste" as T
actor "Guide touristique" as G
rectangle "Système de découverte et de réservation de visites en Casamance" {
  usecase "S'inscrire / Se connecter" as UC1
  usecase "Consulter le catalogue et les fiches" as UC2
  usecase "Calculer la distance (Haversine)" as UC3
  usecase "Explorer la carte et l'itinéraire" as UC4
  usecase "Gérer les favoris (hors ligne)" as UC5
  usecase "Publier un avis et une note" as UC6
  usecase "Réserver une visite guidée" as UC7
  usecase "Valider le formulaire (FormState)" as UC8
  usecase "Choisir un guide local" as UC9
  usecase "Payer (Wave / OM / Sur place)" as UC10
  usecase "Consulter son billet QR Code" as UC11
  usecase "Annuler une réservation" as UC12
  usecase "Accéder à l'espace guide (PIN)" as UC13
  usecase "Rechercher et valider un billet" as UC14
  usecase "Contrôler l'anti-rejeu serveur" as UC15
  usecase "Consulter les statistiques / caisse" as UC16
}
T -- UC1
T -- UC2
T -- UC4
T -- UC5
T -- UC6
T -- UC7
T -- UC11
T -- UC12
UC2 ..> UC3 : <<include>>
UC7 ..> UC8 : <<include>>
UC9 ..> UC7 : <<extend>>
UC7 ..> UC10 : <<include>>
G -- UC13
G -- UC14
G -- UC16
UC14 ..> UC15 : <<include>>
@enduml
""")


# =============================================================================
# FIGURE 2.2 : DIAGRAMME DE SÉQUENCE — RÉSERVATION ET BILLET QR
# =============================================================================
def fig2_2_seq_reservation():
    fig, ax = plt.subplots(figsize=(12.5, 8.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 96)
    ax.axis('off')

    lifelines = [
        (10, "Touriste"),
        (30, "BookingFormScreen\n& PaymentScreen"),
        (53, "ReservationService\n(Flutter)"),
        (75, "ReservationMobile\nController"),
        (92, "MySQL 8\n(Aiven)")
    ]
    for x, label in lifelines:
        ax.add_patch(FancyBboxPatch((x - 7.5, 86), 15, 6.5, boxstyle="square,pad=0.2",
                                    ec=GREEN, fc=GREEN_TINT, lw=1.2, zorder=3))
        ax.text(x, 89.2, label, ha='center', va='center', fontsize=7.3, fontweight='bold', color=BLACK, zorder=4)
        ax.plot([x, x], [86, 6], color=GRAY_LINE, linestyle="--", lw=1.0, zorder=1)

    # Fragment alt (Réseau disponible vs hors ligne)
    ax.add_patch(patches.Rectangle((44, 24), 53, 30, ec=GREEN, fc=WHITE, lw=1.1, linestyle="-", zorder=1))
    ax.add_patch(patches.Rectangle((44, 50.5), 18, 3.5, ec=GREEN, fc=GREEN_TINT, lw=1.0, zorder=2))
    ax.text(53, 52.2, "alt [Réseau actif]", ha='center', va='center', fontsize=7.0, fontweight='bold', color=GREEN, zorder=3)
    ax.plot([44, 97], [34.5, 34.5], color=GRAY_LINE, linestyle="--", lw=0.9, zorder=2)
    ax.text(45.5, 32.2, "[Échec réseau / timeout]", fontsize=6.9, style='italic', color=GRAY_TEXT, zorder=3)

    msgs = [
        (10, 30, 81, "1. Remplit le formulaire et clique « Réserver »", False),
        (30, 30, 76, "2. validate() [FormState] + calcul montant", False),
        (10, 30, 70, "3. Choisit Wave, Orange Money ou SUR_PLACE", False),
        (30, 53, 64, "4. save(reservation) [code ZIG-xxxxx]", False),
        (53, 75, 58, "5. POST /api/reservations (JSON)", False),
        (75, 92, 47, "6. INSERT reservations_mobile", False),
        (92, 75, 42, "7. Entité persistée (id)", True),
        (75, 53, 38, "8. HTTP 201 Created (JSON)", True),
        (53, 53, 28, "9. Sauvegarde cache SharedPreferences", False),
        (53, 30, 19, "10. Réservation confirmée / en attente", True),
        (30, 10, 12, "11. Affiche TicketQrScreen (QrImageView)", True),
    ]

    for x1, x2, y, lbl, ret in msgs:
        if x1 == x2:
            ax.annotate('', xy=(x1 + 0.5, y - 2.2), xytext=(x1 + 0.5, y + 0.8),
                        arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-1.1", color=GREEN, lw=1.1), zorder=3)
            ax.text(x1 + 3.5, y - 0.7, lbl, fontsize=7.0, color=BLACK, va='center',
                    bbox=dict(boxstyle="square,pad=0.1", fc=WHITE, ec="none"))
        else:
            ax.annotate('', xy=(x2, y), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="->", linestyle="--" if ret else "-", color=BLACK, lw=1.1), zorder=3)
            ax.text((x1 + x2) / 2, y + 1.1, lbl, ha='center', va='bottom', fontsize=7.0, color=BLACK,
                    bbox=dict(boxstyle="square,pad=0.1", fc=WHITE, ec="none"), zorder=4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_2_seq_reservation.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig2_2_seq_reservation.puml", """
@startuml
actor Touriste
participant "BookingFormScreen\n& PaymentScreen" as UI
participant "ReservationService\n(Flutter)" as Svc
participant "ReservationMobileController\n(Spring Boot)" as Ctrl
database "MySQL 8 (Aiven)" as DB
Touriste -> UI : Remplit le formulaire et valide
UI -> UI : validate() [FormState] + calcul montant
Touriste -> UI : Choisit Wave / Orange Money / SUR_PLACE
UI -> Svc : save(reservation) [code ZIG-xxxxx]
Svc -> Ctrl : POST /api/reservations (JSON)
alt Réseau actif
  Ctrl -> DB : INSERT INTO reservations_mobile
  DB --> Ctrl : Entité persistée
  Ctrl --> Svc : HTTP 201 Created
else Échec réseau / timeout
  Svc -> Svc : Sauvegarde locale SharedPreferences
end
Svc --> UI : Réservation enregistrée
UI --> Touriste : Affiche TicketQrScreen (QrImageView)
@enduml
""")


# =============================================================================
# FIGURE 2.3 : DIAGRAMME DE SÉQUENCE — VALIDATION GUIDE ET ANTI-REJEU
# =============================================================================
def fig2_3_seq_validation_guide():
    fig, ax = plt.subplots(figsize=(12.5, 7.8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 92)
    ax.axis('off')

    lifelines = [
        (12, "Guide\ntouristique"),
        (36, "GuideDashboardScreen\n(Flutter)"),
        (65, "ReservationMobileController\n(Spring Boot)"),
        (90, "MySQL 8\n(Aiven)")
    ]
    for x, label in lifelines:
        ax.add_patch(FancyBboxPatch((x - 8.5, 82), 17, 6.5, boxstyle="square,pad=0.2",
                                    ec=GREEN, fc=GREEN_TINT, lw=1.2, zorder=3))
        ax.text(x, 85.2, label, ha='center', va='center', fontsize=7.3, fontweight='bold', color=BLACK, zorder=4)
        ax.plot([x, x], [82, 6], color=GRAY_LINE, linestyle="--", lw=1.0, zorder=1)

    # Fragment alt anti-rejeu
    ax.add_patch(patches.Rectangle((22, 10), 74, 44, ec=GREEN, fc=WHITE, lw=1.1, zorder=1))
    ax.add_patch(patches.Rectangle((22, 50.5), 27, 3.5, ec=GREEN, fc=GREEN_TINT, lw=1.0, zorder=2))
    ax.text(35.5, 52.2, "alt [statut == EFFECTUEE]", ha='center', va='center', fontsize=7.0, fontweight='bold', color=GREEN, zorder=3)
    ax.plot([22, 96], [34, 34], color=GRAY_LINE, linestyle="--", lw=0.9, zorder=2)
    ax.text(24, 31.5, "[statut == CONFIRMEE ou EN_ATTENTE]", fontsize=7.0, fontweight='bold', color=BLACK, zorder=3)

    msgs = [
        (12, 36, 77, "1. Saisit PIN « 2026 » (contrôle local) et ouvre l'espace guide", False),
        (12, 36, 71, "2. Saisit la référence du billet (ex. ZIG-42001)", False),
        (36, 65, 65, "3. PUT /api/reservations/{code}/statut {statut: EFFECTUEE}", False),
        (65, 90, 60, "4. findByCodeReservation(code)", False),
        (90, 65, 56, "5. Réservation retournée", True),
        # Branche anti-rejeu
        (65, 36, 45, "6a. HTTP 409 Conflict (RESERVATION_ALREADY_USED)", True),
        (36, 12, 39, "7a. Alerte : visite déjà effectuée et validée", True),
        # Branche nominale
        (65, 90, 26, "6b. UPDATE statut = 'EFFECTUEE'", False),
        (90, 65, 21, "7b. Ligne mise à jour", True),
        (65, 36, 17, "8b. HTTP 200 OK (ReservationMobile)", True),
        (36, 12, 12, "9b. Confirmation validation + mise à jour caisse", True),
    ]
    for x1, x2, y, lbl, ret in msgs:
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="->", linestyle="--" if ret else "-", color=BLACK, lw=1.1), zorder=3)
        ax.text((x1 + x2) / 2, y + 1.0, lbl, ha='center', va='bottom', fontsize=6.9, color=BLACK,
                bbox=dict(boxstyle="square,pad=0.1", fc=WHITE, ec="none"), zorder=4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_3_seq_validation_guide.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig2_3_seq_validation_guide.puml", """
@startuml
actor "Guide touristique" as G
participant "GuideDashboardScreen" as UI
participant "ReservationMobileController" as Ctrl
database "MySQL 8" as DB
G -> UI : Saisit PIN local (2026) et référence billet
UI -> Ctrl : PUT /api/reservations/{code}/statut {statut: EFFECTUEE}
Ctrl -> DB : findByCodeReservation(code)
DB --> Ctrl : ReservationMobile
alt statut == EFFECTUEE
  Ctrl --> UI : HTTP 409 Conflict (ReservationAlreadyUsedException)
  UI --> G : Message de refus (billet déjà validé)
else statut == CONFIRMEE ou EN_ATTENTE
  Ctrl -> DB : UPDATE statut = 'EFFECTUEE'
  DB --> Ctrl : OK
  Ctrl --> UI : HTTP 200 OK
  UI --> G : Validation confirmée et mise à jour des statistiques
end
@enduml
""")


# =============================================================================
# FIGURE 2.4 : DIAGRAMME D'ACTIVITÉS — RÉSERVATION
# =============================================================================
def fig2_4_activites_reservation():
    fig, ax = plt.subplots(figsize=(9.5, 11.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 122)
    ax.axis('off')

    ax.add_patch(patches.Circle((50, 117), 1.6, fc=BLACK, ec=BLACK, zorder=4))

    def act(x, y, text, w=48, h=6.0, tinted=False):
        ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.3,rounding_size=1.8",
                                    ec=GREEN if tinted else BLACK, fc=GREEN_TINT if tinted else WHITE, lw=1.2, zorder=3))
        ax.text(x, y, text, ha='center', va='center', fontsize=8.0, color=BLACK, zorder=4)

    def dia(y, text):
        poly = patches.Polygon([[50, y + 4.3], [61, y], [50, y - 4.3], [39, y]],
                               closed=True, ec=GREEN, fc=WHITE, lw=1.3, zorder=3)
        ax.add_patch(poly)
        ax.text(50, y, text, ha='center', va='center', fontsize=7.3, fontweight='bold', color=GREEN, zorder=4)

    def down(y1, y2, lbl=""):
        ax.annotate('', xy=(50, y2), xytext=(50, y1), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.2), zorder=2)
        if lbl:
            ax.text(51.8, (y1 + y2) / 2, lbl, fontsize=7.5, fontweight='bold', color=BLACK, va='center')

    down(115.4, 110.5)
    act(50, 107.5, "Sélectionner un site patrimonial dans le catalogue")
    down(104.5, 98.5)
    act(50, 95.5, "Saisir date, créneau, nombre de visiteurs et guide optionnel")
    down(92.5, 86.5)
    dia(82, "FormState\nvalide ?")

    # Boucle invalide
    ax.annotate('', xy=(74, 95.5), xytext=(61, 82),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=0,angleB=90,rad=2", color=GRAY_LINE, lw=1.1), zorder=2)
    ax.text(63, 84, "[Non] Corriger les champs", fontsize=7.3, color=GRAY_TEXT)

    down(77.7, 71.5, "[Oui]")
    act(50, 68.5, "Calculer le montant : (tarifEntree × nb) + tarifGuide", tinted=True)
    down(65.5, 59.5)
    dia(55, "Mode de\npaiement ?")

    # Branche Wave / OM
    ax.annotate('', xy=(25, 43.5), xytext=(39, 55),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=180,angleB=90,rad=2", color=BLACK, lw=1.1), zorder=2)
    ax.text(25, 50.5, "[Wave / Orange Money]", fontsize=7.3, fontweight='bold', color=GREEN, ha='center')
    act(25, 40, "Simuler le paiement mobile\nStatut = CONFIRMEE", w=38, h=6.8)

    # Branche SUR_PLACE
    ax.annotate('', xy=(75, 43.5), xytext=(61, 55),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=0,angleB=90,rad=2", color=BLACK, lw=1.1), zorder=2)
    ax.text(75, 50.5, "[SUR_PLACE]", fontsize=7.3, fontweight='bold', color=BLACK, ha='center')
    act(75, 40, "Enregistrer le paiement différé\nStatut = EN_ATTENTE", w=38, h=6.8)

    # Jonction
    ax.annotate('', xy=(40, 30), xytext=(25, 36.5),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=-90,angleB=0,rad=2", color=BLACK, lw=1.1), zorder=2)
    ax.annotate('', xy=(60, 30), xytext=(75, 36.5),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=-90,angleB=180,rad=2", color=BLACK, lw=1.1), zorder=2)
    ax.add_patch(patches.Rectangle((35, 29), 30, 1.5, fc=BLACK, ec=BLACK, zorder=4))

    down(29, 23.5)
    act(50, 20.5, "Enregistrer via API REST et en cache SharedPreferences", tinted=True)
    down(17.5, 12.0)
    act(50, 9.0, "Générer et afficher le billet numérique (QR Code ZIG-xxxxx)")
    down(6.0, 2.8)
    ax.add_patch(patches.Circle((50, 1.5), 1.8, fc="none", ec=BLACK, lw=1.4, zorder=4))
    ax.add_patch(patches.Circle((50, 1.5), 1.1, fc=BLACK, ec=BLACK, zorder=4))

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_4_activites_reservation.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig2_4_activites_reservation.puml", """
@startuml
start
:Sélectionner un site patrimonial;
repeat
  :Saisir date, créneau, effectif et guide optionnel;
repeat while (FormState valide ?) is (Non)
:Calculer montant = (tarifEntree * nb) + tarifGuide;
if (Mode de paiement ?) then (Wave / Orange Money)
  :Simuler paiement mobile (statut = CONFIRMEE);
else (SUR_PLACE)
  :Règlement différé au guichet (statut = EN_ATTENTE);
endif
:Enregistrer via API REST et en cache SharedPreferences;
:Générer et afficher le billet QR Code (ZIG-xxxxx);
stop
@enduml
""")


# =============================================================================
# FIGURE 2.5 : DIAGRAMME D'ÉTATS-TRANSITIONS
# =============================================================================
def fig2_5_etats_reservation():
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis('off')

    ax.add_patch(patches.Circle((7, 43), 1.5, fc=BLACK, ec=BLACK, zorder=4))

    def state(x, y, name, desc, tinted=False):
        ax.add_patch(FancyBboxPatch((x - 11.5, y - 4.5), 23, 9.0, boxstyle="round,pad=0.3,rounding_size=2",
                                    ec=GREEN if tinted else BLACK, fc=GREEN_TINT if tinted else WHITE, lw=1.3, zorder=3))
        ax.text(x, y + 1.5, name, ha='center', va='center', fontsize=8.5, fontweight='bold', color=GREEN if tinted else BLACK, zorder=4)
        ax.plot([x - 11.5, x + 11.5], [y - 0.3, y - 0.3], color=GRAY_LINE, lw=0.7, zorder=4)
        ax.text(x, y - 2.3, desc, ha='center', va='center', fontsize=6.9, color=GRAY_TEXT, zorder=4)

    state(29, 43, "EN_ATTENTE", "Paiement SUR_PLACE")
    state(65, 43, "CONFIRMEE", "Payée (Wave / OM)", tinted=True)
    state(65, 16, "EFFECTUEE", "Validée par le guide", tinted=True)
    state(29, 16, "ANNULEE", "Annulée avant visite")

    # Initial -> EN_ATTENTE
    ax.annotate('', xy=(17.5, 43), xytext=(8.5, 43), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.2))
    ax.text(13, 45, "SUR_PLACE", ha='center', fontsize=6.8)

    # Initial -> CONFIRMEE
    ax.annotate('', xy=(65, 47.8), xytext=(7, 44.5),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.22", color=GREEN, lw=1.2))
    ax.text(36, 56, "Paiement mobile (Wave / Orange Money)", ha='center', fontsize=7.2, color=GREEN, fontweight='bold')

    # EN_ATTENTE -> CONFIRMEE
    ax.annotate('', xy=(53.5, 43), xytext=(40.5, 43), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.1))
    ax.text(47, 45, "paiement confirmé", ha='center', fontsize=6.8)

    # EN_ATTENTE -> EFFECTUEE (encaissement sur place)
    ax.annotate('', xy=(53.5, 19), xytext=(40.5, 39.5), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.1))
    ax.text(45, 30, "encaisser +\nvalider guide", ha='center', fontsize=6.7,
            bbox=dict(boxstyle="square,pad=0.1", fc=WHITE, ec="none"))

    # CONFIRMEE -> EFFECTUEE
    ax.annotate('', xy=(65, 20.8), xytext=(65, 38.2), arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.3))
    ax.text(66.5, 29.5, "validation guide\n[anti-rejeu HTTP 409]", ha='left', fontsize=6.9, color=GREEN, fontweight='bold')

    # EN_ATTENTE -> ANNULEE
    ax.annotate('', xy=(29, 20.8), xytext=(29, 38.2), arrowprops=dict(arrowstyle="->", color=GRAY_LINE, lw=1.1))
    ax.text(27.5, 29.5, "annulation", ha='right', fontsize=6.8, color=GRAY_TEXT)

    # CONFIRMEE -> ANNULEE
    ax.annotate('', xy=(40.5, 16), xytext=(53.5, 39), arrowprops=dict(arrowstyle="->", color=GRAY_LINE, lw=1.0, linestyle="--"))

    # Finaux
    for fx, sx in [(88, 76.5), (9, 17.5)]:
        ax.add_patch(patches.Circle((fx, 16), 2.0, fc="none", ec=BLACK, lw=1.3, zorder=4))
        ax.add_patch(patches.Circle((fx, 16), 1.2, fc=BLACK, ec=BLACK, zorder=4))
        ax.annotate('', xy=(fx - 2.1 if fx > sx else fx + 2.1, 16), xytext=(sx, 16),
                    arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.1))

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_5_etats_reservation.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig2_5_etats_reservation.puml", """
@startuml
[*] --> EN_ATTENTE : mode = SUR_PLACE
[*] --> CONFIRMEE : paiement Wave / Orange Money
EN_ATTENTE --> CONFIRMEE : paiement confirmé
EN_ATTENTE --> EFFECTUEE : encaissement sur place + validation guide
CONFIRMEE --> EFFECTUEE : validation guide (PUT /statut)
EN_ATTENTE --> ANNULEE : annulation touriste
CONFIRMEE --> ANNULEE : annulation touriste
EFFECTUEE --> [*]
ANNULEE --> [*]
note right of EFFECTUEE : Revalidation refusée côté serveur (HTTP 409 Conflict)
@enduml
""")


# =============================================================================
# FIGURE 3.1 : DIAGRAMME DE COMPOSANTS
# =============================================================================
def fig3_1_composants():
    fig, ax = plt.subplots(figsize=(13, 7.6), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 78)
    ax.axis('off')

    def cmp(x, y, w, h, title, sub="", tinted=False):
        ax.add_patch(patches.Rectangle((x, y), w, h, ec=GREEN if tinted else BLACK,
                                       fc=GREEN_TINT if tinted else WHITE, lw=1.1, zorder=3))
        ax.add_patch(patches.Rectangle((x - 1.3, y + h - 2.4), 2.4, 1.1, ec=BLACK, fc=WHITE, lw=0.8, zorder=4))
        ax.add_patch(patches.Rectangle((x - 1.3, y + h - 4.4), 2.4, 1.1, ec=BLACK, fc=WHITE, lw=0.8, zorder=4))
        ax.text(x + w / 2, y + h / 2 + (1.2 if sub else 0), title, ha='center', va='center',
                fontsize=7.3, fontweight='bold', color=BLACK, zorder=5)
        if sub:
            ax.text(x + w / 2, y + 2.1, sub, ha='center', va='center', fontsize=6.5, color=GRAY_TEXT, zorder=5)

    # Sous-système Flutter
    ax.add_patch(patches.Rectangle((3, 6), 38, 66, ec=GREEN, fc=WHITE, lw=1.4, zorder=1))
    ax.text(22, 69, "«subsystem» Application Flutter (Android / Web)", ha='center', fontsize=8.3, fontweight='bold', color=GREEN)
    cmp(6, 54, 32, 10, "Écrans UI (Material 3)", "Catalogue, Carte, Réservation, Billet QR, Guide", tinted=True)
    cmp(6, 39, 32, 10, "Services applicatifs Dart", "Patrimoine, Reservation, Auth, Favorites, Location")
    cmp(6, 24, 32, 10, "Client HTTP (package http)", "Timeout 2-4 s, sérialisation JSON")
    cmp(6, 10, 32, 9.5, "Stockage local (SharedPreferences)", "Favoris, réservations et session hors ligne", tinted=True)

    # Sous-système Spring Boot
    ax.add_patch(patches.Rectangle((49, 6), 34, 66, ec=GREEN, fc=WHITE, lw=1.4, zorder=1))
    ax.text(66, 69, "«subsystem» API Spring Boot 3 (Java 21)", ha='center', fontsize=8.3, fontweight='bold', color=GREEN)
    cmp(52, 54, 28, 10, "Contrôleurs REST (4)", "Patrimoine, Reservation, Auth, Avis", tinted=True)
    cmp(52, 40, 28, 9.5, "Service & Mapper (Patrimoine)", "PatrimoineServiceImpl, PatrimoineMapper")
    cmp(52, 26, 28, 9.5, "Repositories Spring Data JPA (5)", "Accès CRUD aux tables MySQL")
    cmp(52, 10, 28, 11, "Sécurité & Exceptions", "BCryptPasswordEncoder + @RestControllerAdvice", tinted=True)

    # Base de données
    ax.add_patch(patches.Rectangle((88, 22), 10, 32, ec=BLACK, fc=GREEN_TINT, lw=1.3, zorder=2))
    ax.text(93, 38, "«database»\nMySQL 8\n(Aiven)", ha='center', va='center', fontsize=7.6, fontweight='bold', color=BLACK)

    # Liaisons internes Flutter
    ax.annotate('', xy=(22, 49), xytext=(22, 54), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.0))
    ax.annotate('', xy=(22, 34), xytext=(22, 39), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.0))
    ax.annotate('', xy=(12, 19.5), xytext=(12, 39), arrowprops=dict(arrowstyle="->", color=GRAY_LINE, lw=1.0, linestyle="--"))

    # Liaison REST
    ax.annotate('', xy=(52, 59), xytext=(38, 29),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.12", color=GREEN, lw=1.4))
    ax.text(45, 47, "REST\nJSON\nHTTPS", ha='center', va='center', fontsize=7.0, fontweight='bold', color=GREEN,
            bbox=dict(boxstyle="square,pad=0.15", fc=WHITE, ec="none"))

    # Liaisons internes Backend
    ax.annotate('', xy=(66, 49.5), xytext=(66, 54), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.0))
    ax.annotate('', xy=(66, 35.5), xytext=(66, 40), arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.0))
    ax.annotate('', xy=(77, 35.5), xytext=(77, 54), arrowprops=dict(arrowstyle="->", color=GRAY_LINE, lw=0.9, linestyle="--"))

    # Liaison JDBC
    ax.annotate('', xy=(88, 31), xytext=(80, 31), arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4))
    ax.text(84, 34, "JDBC\nSSL", ha='center', fontsize=6.8, fontweight='bold', color=GREEN)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_1_composants.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig3_1_composants.puml", """
@startuml
package "Application Flutter (Android / Web)" {
  [Écrans UI Material 3] --> [Services applicatifs Dart]
  [Services applicatifs Dart] --> [Client HTTP]
  [Services applicatifs Dart] ..> [SharedPreferences]
}
package "API Spring Boot 3 (Java 21)" {
  [Contrôleurs REST] --> [PatrimoineServiceImpl & MapStruct]
  [PatrimoineServiceImpl & MapStruct] --> [Repositories JPA]
  [Contrôleurs REST] ..> [Repositories JPA]
  [Contrôleurs REST] ..> [GlobalExceptionHandler & BCrypt]
}
database "MySQL 8 (Aiven)" as DB
[Client HTTP] --> [Contrôleurs REST] : HTTPS / JSON
[Repositories JPA] --> DB : JDBC / SSL
@enduml
""")


# =============================================================================
# FIGURE 3.2 : DIAGRAMME DE PACKAGES
# =============================================================================
def fig3_2_packages():
    fig, ax = plt.subplots(figsize=(12.5, 7.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 74)
    ax.axis('off')

    def pkg(x, y, w, h, name, items, tinted=False):
        # Onglet de dossier UML
        ax.add_patch(patches.Rectangle((x, y + h), min(w * 0.55, 22), 3.2,
                                       ec=GREEN if tinted else BLACK, fc=GREEN_TINT if tinted else WHITE, lw=1.1, zorder=3))
        ax.text(x + 1.0, y + h + 1.6, name, ha='left', va='center', fontsize=7.3, fontweight='bold', color=GREEN if tinted else BLACK, zorder=4)
        ax.add_patch(patches.Rectangle((x, y), w, h, ec=GREEN if tinted else BLACK, fc=WHITE, lw=1.1, zorder=2))
        cy = y + h - 2.6
        for it in items:
            ax.text(x + 1.5, cy, "• " + it, fontsize=7.0, fontfamily='monospace', color=BLACK, va='center', zorder=4)
            cy -= 3.1

    ax.text(25, 71, "Frontend Flutter (lib/)", ha='center', fontsize=9.5, fontweight='bold', color=GREEN)
    ax.text(74, 71, "Backend Spring Boot (sn.zig.patrimoine)", ha='center', fontsize=9.5, fontweight='bold', color=GREEN)

    pkg(4, 43, 42, 21, "lib/core", ["config (api_config.dart)", "models (patrimoine, reservation, utilisateur, avis)", "theme (app_theme.dart)", "utils (site_media_helper.dart)", "widgets (casamance_widgets.dart)"], tinted=True)
    pkg(4, 21, 42, 16, "lib/features_colle", ["auth (login, register, profile, auth_service)", "catalogue (home, sites_list, site_detail)", "map (map_explore, location_service)", "reviews & splash"])
    pkg(4, 3, 42, 13, "lib/features_thiamba", ["reservation, payment & ticketing (QR)", "guide (guide_dashboard_screen) & my_bookings", "favorites & services (reservation, favorites)"])

    pkg(54, 46, 42, 18, "controller & exception", ["PatrimoineController, ReservationMobileController", "AuthMobileController, AvisMobileController", "GlobalExceptionHandler (@RestControllerAdvice)", "ResourceNotFound / ReservationAlreadyUsed / BadRequest"], tinted=True)
    pkg(54, 26, 42, 14, "service, dto & mappers", ["IPatrimoineService / PatrimoineServiceImpl", "PatrimoineDto", "PatrimoineMapper (MapStruct)"])
    pkg(54, 3, 42, 17, "model & repository", ["Patrimoine, ReservationMobile, AvisMobile", "UtilisateurBdd, CompteMobile", "5 interfaces JpaRepository", "MsDataInitializer (jeu de données initial)"])

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_2_packages.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig3_2_packages.puml", """
@startuml
package "lib (Flutter)" {
  package "core" {
    [config]
    [models]
    [theme]
    [utils]
    [widgets]
  }
  package "features_colle" {
    [auth]
    [catalogue]
    [map]
    [reviews]
    [splash]
  }
  package "features_thiamba" {
    [reservation]
    [payment]
    [ticketing]
    [guide]
    [my_bookings]
    [favorites]
    [services]
  }
}
package "sn.zig.patrimoine (Spring Boot)" {
  package "controller" {}
  package "exception" {}
  package "service" {}
  package "dto" {}
  package "mappers" {}
  package "repository" {}
  package "model" {}
}
@enduml
""")


# =============================================================================
# FIGURE 3.3 : DIAGRAMME DE DÉPLOIEMENT RÉEL
# =============================================================================
def fig3_3_deploiement():
    fig, ax = plt.subplots(figsize=(13, 7.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 74)
    ax.axis('off')

    def node(x, y, w, h, stereo, title, lines, tinted=False):
        d = 2.0
        ax.add_patch(patches.Polygon([[x, y + h], [x + d, y + h + d], [x + w + d, y + h + d], [x + w, y + h]],
                                     closed=True, fc=GREEN_TINT if tinted else "#EAEAEA", ec=GREEN if tinted else BLACK, lw=1.0, zorder=2))
        ax.add_patch(patches.Polygon([[x + w, y], [x + w + d, y + d], [x + w + d, y + h + d], [x + w, y + h]],
                                     closed=True, fc="#D9E8E1" if tinted else "#DCDCDC", ec=GREEN if tinted else BLACK, lw=1.0, zorder=2))
        ax.add_patch(patches.Rectangle((x, y), w, h, fc=WHITE, ec=GREEN if tinted else BLACK, lw=1.2, zorder=3))
        ax.text(x + w / 2, y + h - 3.2, f"«{stereo}»\n{title}", ha='center', va='top',
                fontsize=7.8, fontweight='bold', color=GREEN if tinted else BLACK, zorder=4)
        ax.plot([x, x + w], [y + h - 10.5, y + h - 10.5], color=GRAY_LINE, lw=0.7, zorder=4)
        cy = y + h - 14.5
        for ln in lines:
            ax.text(x + 1.5, cy, ln, fontsize=6.9, color=BLACK, va='center', zorder=4)
            cy -= 4.5

    node(3, 18, 20, 44, "device", "Client utilisateur", [
        "• Android (APK Flutter)",
        "• Navigateur Web",
        "• Cache local :",
        "  SharedPreferences"
    ])

    node(29, 18, 21, 44, "service Render", "casamance-frontend", [
        "• Conteneur Docker",
        "• Nginx Alpine (port 80)",
        "• Fichiers Flutter Web SPA",
        "• Proxy /api/ -> backend",
        "  (proxy_ssl_server_name)"
    ], tinted=True)

    node(56, 18, 21, 44, "service Render", "casamance-backend", [
        "• Docker multi-étapes",
        "• JRE 21 Alpine (non-root)",
        "• ms-patrimoine.jar",
        "• Spring Boot 3.2.5",
        "• Port dynamique ${PORT}"
    ], tinted=True)

    node(83, 18, 14, 44, "cloud Aiven", "MySQL 8", [
        "• Base managée",
        "• 5 tables JPA",
        "• Accès JDBC",
        "  chiffré SSL"
    ])

    # Connexions
    def link(x1, x2, y, lbl):
        ax.annotate('', xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", color=BLACK, lw=1.2), zorder=5)
        ax.text((x1 + x2) / 2, y + 2.5, lbl, ha='center', fontsize=6.7, fontweight='bold', color=GREEN)

    link(25, 29, 44, "HTTPS")
    link(52, 56, 44, "HTTPS\n/api/")
    link(79, 83, 44, "JDBC\nSSL")

    # Connexion directe Android -> Backend
    ax.annotate('', xy=(66, 17.5), xytext=(13, 17.5),
                arrowprops=dict(arrowstyle="<->", connectionstyle="arc3,rad=0.18", color=GRAY_LINE, lw=1.1, linestyle="--"), zorder=5)
    ax.text(40, 7.5, "Application Android : appels HTTPS directs vers casamance-backend-gwav.onrender.com/api",
            ha='center', fontsize=7.0, style='italic', color=GRAY_TEXT)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_3_deploiement.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig3_3_deploiement.puml", """
@startuml
node "Terminal utilisateur\n(Android / Navigateur)" as Client {
  artifact "Application Flutter"
  artifact "SharedPreferences"
}
node "Render : casamance-frontend\n(Docker Nginx Alpine)" as Front {
  artifact "Flutter Web SPA"
  component "Reverse Proxy /api/ (SNI)"
}
node "Render : casamance-backend\n(Docker JRE 21 Alpine)" as Back {
  artifact "ms-patrimoine.jar\n(Spring Boot 3.2.5)"
}
node "Aiven Cloud" as Aiven {
  database "MySQL 8"
}
Client <--> Front : HTTPS
Front <--> Back : HTTPS /api/ (SNI)
Client <..> Back : HTTPS direct (Android)
Back <--> Aiven : JDBC over SSL/TLS
@enduml
""")


# =============================================================================
# FIGURE 3.4 : DIAGRAMME DE CLASSES MÉTIER (ENTITÉS RÉELLES)
# =============================================================================
def fig3_4_classes():
    fig, ax = plt.subplots(figsize=(13.5, 9.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 96)
    ax.axis('off')

    def cls(x, y, w, h, name, attrs, tinted=False):
        ax.add_patch(patches.Rectangle((x, y), w, h, ec=GREEN if tinted else BLACK, fc=WHITE, lw=1.2, zorder=2))
        hh = 4.6
        ax.add_patch(patches.Rectangle((x, y + h - hh), w, hh, ec=GREEN if tinted else BLACK,
                                       fc=GREEN if tinted else BLACK, zorder=3))
        ax.text(x + w / 2, y + h - hh / 2, name, ha='center', va='center', fontsize=8.0, fontweight='bold', color=WHITE, zorder=4)
        cy = y + h - hh - 2.2
        for a in attrs:
            ax.text(x + 1.2, cy, a, fontsize=6.6, fontfamily='monospace', color=BLACK, va='center', zorder=4)
            cy -= 2.4

    cls(3, 52, 29, 38, "Patrimoine (patrimoines)", [
        "- id : Long [PK]",
        "- codePatrimoine : String",
        "- nomPatrimoine : String",
        "- descriptionPatrimoine : String",
        "- historiquePatrimoine : String",
        "- adressePatrimoine : String",
        "- capacitePatrimoine : int",
        "- latitudePatrimoine : Double",
        "- longitudePatrimoine : Double",
        "---",
        "(tarifEntree géré côté Flutter)"
    ], tinted=True)

    cls(37, 48, 30, 42, "ReservationMobile (reservations_mobile)", [
        "- id : Long [PK]",
        "- patrimoineId : Long [ref]",
        "- nomPatrimoine : String",
        "- nomTouriste : String",
        "- dateVisite : String",
        "- creneauHoraire : String",
        "- nombrePersonnes : int",
        "- nomGuide : String",
        "- montantTotal : double",
        "- modePaiement : String",
        "- statut : String",
        "- codeReservation : String [UNIQUE]"
    ], tinted=True)

    cls(72, 54, 25, 36, "UtilisateurBdd (utilisateurs)", [
        "- id : Long [PK]",
        "- username : String [UNIQUE]",
        "- password : String [BCrypt]",
        "- prenom : String",
        "- nom : String",
        "- email : String [UNIQUE]",
        "- telephone : String",
        "- role : String",
        "- actif : Boolean",
        "- dateInscription : LocalDateTime"
    ])

    cls(3, 10, 29, 24, "AvisMobile (avis_mobile)", [
        "- id : Long [PK]",
        "- patrimoineId : Long [ref]",
        "- auteur : String",
        "- note : int",
        "- commentaire : String",
        "- datePublication : String"
    ])

    cls(72, 10, 25, 28, "CompteMobile (comptes_mobile)", [
        "- id : Long [PK]",
        "- nomComplet : String",
        "- email : String [UNIQUE]",
        "- motDePasse : String [BCrypt]",
        "- telephone : String",
        "- role : String (TOURISTE|GUIDE)",
        "- languesParlees : String",
        "- tarifGuideJournalier : Double"
    ])

    # Associations logiques (pointillées car liens par identifiant / sans @ManyToOne)
    ax.plot([32, 37], [70, 70], color=GREEN, lw=1.2, linestyle="--")
    ax.text(34.5, 72.2, "1 .. 0..*", ha='center', fontsize=6.9, fontweight='bold', color=GREEN)
    ax.text(34.5, 67.5, "patrimoineId", ha='center', fontsize=6.4, color=GRAY_TEXT)

    ax.plot([17.5, 17.5], [52, 34], color=GREEN, lw=1.2, linestyle="--")
    ax.text(19, 43, "1 .. 0..*\n(patrimoineId)", fontsize=6.6, color=GREEN, va='center')

    ax.plot([84.5, 84.5], [54, 38], color=GRAY_LINE, lw=1.0, linestyle="--")
    ax.text(85.8, 46, "synchronisé\npar email", fontsize=6.5, color=GRAY_TEXT, va='center')

    ax.text(52, 18, "Note de conception :\nLes associations entre Patrimoine, ReservationMobile et AvisMobile\nsont des références logiques portées par l'attribut patrimoineId\n(sans clé étrangère JPA @ManyToOne) afin de simplifier la\nsynchronisation avec le cache hors ligne Flutter.",
            ha='center', va='center', fontsize=7.0, color=GRAY_TEXT,
            bbox=dict(boxstyle="square,pad=0.5", fc=GREEN_TINT, ec=GREEN, lw=0.8))

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_4_classes.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig3_4_classes.puml", """
@startuml
class Patrimoine {
  - id : Long
  - codePatrimoine : String
  - nomPatrimoine : String
  - descriptionPatrimoine : String
  - historiquePatrimoine : String
  - adressePatrimoine : String
  - capacitePatrimoine : int
  - latitudePatrimoine : Double
  - longitudePatrimoine : Double
}
class ReservationMobile {
  - id : Long
  - patrimoineId : Long
  - nomPatrimoine : String
  - nomTouriste : String
  - dateVisite : String
  - creneauHoraire : String
  - nombrePersonnes : int
  - nomGuide : String
  - montantTotal : double
  - modePaiement : String
  - statut : String
  - codeReservation : String
}
class AvisMobile {
  - id : Long
  - patrimoineId : Long
  - auteur : String
  - note : int
  - commentaire : String
  - datePublication : String
}
class UtilisateurBdd {
  - id : Long
  - username : String
  - password : String
  - prenom : String
  - nom : String
  - email : String
  - role : String
}
class CompteMobile {
  - id : Long
  - nomComplet : String
  - email : String
  - motDePasse : String
  - role : String
  - tarifGuideJournalier : Double
}
Patrimoine "1" .. "0..*" ReservationMobile : patrimoineId
Patrimoine "1" .. "0..*" AvisMobile : patrimoineId
UtilisateurBdd .. CompteMobile : email
@enduml
""")


# =============================================================================
# FIGURE 3.5 : DIAGRAMME D'OBJETS (SCÉNARIO CARABANE RÉEL)
# =============================================================================
def fig3_5_objets():
    fig, ax = plt.subplots(figsize=(12, 5.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis('off')

    def obj(x, y, w, h, title, lines, tinted=False):
        ax.add_patch(patches.Rectangle((x, y), w, h, ec=GREEN if tinted else BLACK, fc=WHITE, lw=1.2, zorder=2))
        ax.add_patch(patches.Rectangle((x, y + h - 5.2), w, 5.2, ec=GREEN if tinted else BLACK,
                                       fc=GREEN_TINT if tinted else WHITE, lw=1.1, zorder=3))
        ax.text(x + w / 2, y + h - 2.6, title, ha='center', va='center', fontsize=7.6,
                fontweight='bold', color=GREEN if tinted else BLACK, zorder=4)
        # Soulignement UML d'instance
        ax.plot([x + 3, x + w - 3], [y + h - 4.1, y + h - 4.1], color=GREEN if tinted else BLACK, lw=0.7, zorder=4)
        cy = y + h - 8.2
        for ln in lines:
            ax.text(x + 1.3, cy, ln, fontsize=6.7, fontfamily='monospace', color=BLACK, va='center', zorder=4)
            cy -= 3.2

    obj(3, 8, 28, 36, "carabane : Patrimoine", [
        "id = 4",
        "codePatrimoine = \"PAT-CAR-004\"",
        "nomPatrimoine = \"Île Historique",
        "  de Carabane\"",
        "capacitePatrimoine = 300",
        "latitude = 12.5567",
        "longitude = -16.7025",
        "(tarif Flutter = 3 000 FCFA)"
    ])

    obj(36, 5, 31, 42, "res01 : ReservationMobile", [
        "id = 1",
        "patrimoineId = 4",
        "codeReservation = \"ZIG-42001\"",
        "nomTouriste = \"Moussa Diop\"",
        "dateVisite = \"2026-12-12\"",
        "creneauHoraire = \"09h00-12h00\"",
        "nombrePersonnes = 2",
        "nomGuide = \"M. L. Diedhiou\"",
        "montantTotal = 16000.0 FCFA",
        "modePaiement = \"WAVE\"",
        "statut = \"EFFECTUEE\""
    ], tinted=True)

    obj(72, 11, 25, 30, "guide01 : CompteMobile", [
        "id = 2",
        "nomComplet = \"Mamadou Lamine",
        "  Diedhiou\"",
        "email = \"guide@uasz.sn\"",
        "role = \"GUIDE\"",
        "tarifGuideJournalier = 10000.0"
    ])

    ax.plot([31, 36], [26, 26], color=GREEN, lw=1.2)
    ax.plot([67, 72], [26, 26], color=BLACK, lw=1.2)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_5_objets.png"), dpi=300, bbox_inches='tight', facecolor=WHITE)
    plt.close()

    save_puml("fig3_5_objets.puml", """
@startuml
object "carabane : Patrimoine" as P {
  id = 4
  codePatrimoine = "PAT-CAR-004"
  nomPatrimoine = "Île Historique de Carabane"
  latitudePatrimoine = 12.5567
  longitudePatrimoine = -16.7025
}
object "res01 : ReservationMobile" as R {
  codeReservation = "ZIG-42001"
  patrimoineId = 4
  nomTouriste = "Moussa Diop"
  nombrePersonnes = 2
  montantTotal = 16000.0
  modePaiement = "WAVE"
  statut = "EFFECTUEE"
}
object "guide01 : CompteMobile" as G {
  nomComplet = "Mamadou Lamine Diedhiou"
  role = "GUIDE"
  tarifGuideJournalier = 10000.0
}
P -- R
R -- G
@enduml
""")


if __name__ == "__main__":
    fig2_1_use_case()
    fig2_2_seq_reservation()
    fig2_3_seq_validation_guide()
    fig2_4_activites_reservation()
    fig2_5_etats_reservation()
    fig3_1_composants()
    fig3_2_packages()
    fig3_3_deploiement()
    fig3_4_classes()
    fig3_5_objets()
    print("[OK] 10 diagrammes UML sobres (noir/vert) + 10 fichiers .puml générés dans", OUT_DIR)
