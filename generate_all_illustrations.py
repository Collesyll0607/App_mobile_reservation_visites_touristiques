"""
Générateur d'illustrations professionnelles et de diagrammes UML haute fidélité
pour le Mémoire de Licence en Ingénierie Informatique (Génie Logiciel)
Université Assane Seck de Ziguinchor (UASZ)
Auteurs : Collé SYLL (202300489) & Ndeye Thiamba FAYE (202300488)
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, BoxStyle, ArrowStyle
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = "assets/illustrations"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Charte graphique officielle
C_PRIMARY = "#145C42"       # Vert UASZ profond
C_PRIMARY_LIGHT = "#E8F4F0" # Vert pastel
C_ACCENT = "#C8754D"        # Ocre terre cuite
C_ACCENT_LIGHT = "#FDF4EE"  # Ocre clair
C_DARK = "#1E293B"          # Gris anthracite
C_BORDER = "#94A3B8"        # Gris bordure
C_BG = "#FFFFFF"            # Fond blanc
C_BLUE = "#0284C7"          # Bleu technologique
C_BLUE_LIGHT = "#E0F2FE"    # Bleu pastel
C_WARN = "#D97706"          # Ambre warning
C_SUCCESS = "#16A34A"       # Vert succès

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = C_BORDER
plt.rcParams['axes.linewidth'] = 0.8

# =============================================================================
# 1. DIAGRAMME DE CAS D'UTILISATION (USE CASE DIAGRAM)
# =============================================================================
def generate_use_case_diagram():
    fig, ax = plt.subplots(figsize=(13, 9), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Titre général
    ax.text(50, 97, "Figure 2.1 : Diagramme UML global des Cas d'Utilisation du système", 
            ha='center', va='top', fontsize=13, fontweight='bold', color=C_PRIMARY)

    # Cadre du système (System Boundary)
    sys_box = FancyBboxPatch((22, 5), 56, 88, boxstyle="round,pad=1,rounding_size=2",
                             ec=C_PRIMARY, fc="#F8FAF9", lw=2, zorder=1)
    ax.add_patch(sys_box)
    ax.text(50, 90, "« Système de Réservation et Valorisation Touristique en Casamance »", 
            ha='center', va='center', fontsize=11, fontweight='bold', color=C_PRIMARY, zorder=2)

    # Fonction pour dessiner un acteur
    def draw_actor(x, y, name, role=""):
        # Tête
        circle = patches.Circle((x, y+4), 1.8, ec=C_DARK, fc="#FFE8D6", lw=1.8, zorder=4)
        ax.add_patch(circle)
        # Corps
        ax.plot([x, x], [y+2.2, y-2.5], color=C_DARK, lw=2, zorder=4)
        # Bras
        ax.plot([x-3, x+3], [y+0.5, y+0.5], color=C_DARK, lw=2, zorder=4)
        # Jambes
        ax.plot([x, x-2.5], [y-2.5, y-6], color=C_DARK, lw=2, zorder=4)
        ax.plot([x, x+2.5], [y-2.5, y-6], color=C_DARK, lw=2, zorder=4)
        # Nom
        ax.text(x, y-8.5, f"«actor»\n{name}", ha='center', va='top', fontsize=9.5, fontweight='bold', color=C_DARK, zorder=4)
        if role:
            ax.text(x, y-12, role, ha='center', va='top', fontsize=8, color="#64748B", style='italic', zorder=4)

    draw_actor(10, 60, "Touriste / Visiteur", "(Client Mobile / Web)")
    draw_actor(90, 60, "Guide Touristique", "(Espace Contrôle & Audit)")
    draw_actor(90, 22, "Administrateur", "(Supervision Cloud)")

    # Fonction pour dessiner un cas d'utilisation (ovale)
    def draw_uc(x, y, text, w=24, h=5.2, fc=C_PRIMARY_LIGHT, ec=C_PRIMARY):
        ellipse = patches.Ellipse((x, y), w, h, ec=ec, fc=fc, lw=1.4, zorder=3)
        ax.add_patch(ellipse)
        ax.text(x, y, text, ha='center', va='center', fontsize=8, fontweight='medium', color=C_DARK, zorder=4)

    # Use Cases Touriste
    draw_uc(37, 82, "Consulter catalogue patrimonial")
    draw_uc(63, 82, "Calculer proximité (Haversine)", fc="#F1F5F9", ec="#64748B")
    draw_uc(37, 73, "Filtrer & rechercher circuits")
    draw_uc(37, 64, "Gérer favoris (Mode Hors-Ligne)")
    draw_uc(37, 53, "Effectuer une réservation")
    draw_uc(63, 53, "Valider saisie (FormState)", fc="#F1F5F9", ec="#64748B")
    draw_uc(63, 44, "Payer par Wave / Orange Money", fc=C_ACCENT_LIGHT, ec=C_ACCENT)
    draw_uc(63, 36, "Payer au guichet sur place", fc=C_ACCENT_LIGHT, ec=C_ACCENT)
    draw_uc(37, 40, "Afficher billet QR Code sécurisé")

    # Use Cases Guide
    draw_uc(63, 26, "Déverrouiller Espace Guide (PIN)", fc="#FEF3C7", ec=C_WARN)
    draw_uc(63, 18, "Scanner / Valider billet QR Code", fc=C_PRIMARY_LIGHT, ec=C_PRIMARY)
    draw_uc(37, 18, "Contrôle anti-rejeu atomique", fc="#F1F5F9", ec="#64748B")
    draw_uc(63, 10, "Consulter audit caisse & arrivées")

    # Lignes d'association Acteur -> Cas
    # Touriste
    for uy in [82, 73, 64, 53, 40]:
        ax.plot([12, 25], [60, uy], color=C_DARK, lw=1.2, zorder=2)

    # Guide
    for uy in [26, 18, 10]:
        ax.plot([88, 75], [60, uy], color=C_DARK, lw=1.2, zorder=2)

    # Admin
    ax.plot([88, 75], [22, 10], color=C_DARK, lw=1.2, zorder=2)

    # Relations <<include>> et <<extend>>
    def draw_rel(x1, y1, x2, y2, label, style="-->"):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", linestyle="--", color="#475569", lw=1.2), zorder=3)
        mx, my = (x1 + x2)/2, (y1 + y2)/2
        ax.text(mx, my+1.2, label, ha='center', va='center', fontsize=7.2, color="#334155",
                bbox=dict(boxstyle="square,pad=0.2", fc="white", ec="none", alpha=0.85), zorder=5)

    draw_rel(49, 82, 51, 82, "«include»")
    draw_rel(49, 53, 51, 53, "«include»")
    draw_rel(49, 51, 52, 45, "«extend»")
    draw_rel(49, 50, 52, 38, "«extend»")
    draw_rel(49, 18, 51, 18, "«include»")

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_use_case.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_use_case.png généré")

# =============================================================================
# 2. DIAGRAMME D'ACTIVITÉS (PROCESSUS DE RÉSERVATION)
# =============================================================================
def generate_activity_diagram():
    fig, ax = plt.subplots(figsize=(10, 13), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 130)
    ax.axis('off')

    ax.text(50, 126, "Figure 2.2 : Diagramme d'Activités UML — Parcours de Réservation et Paiement", 
            ha='center', va='top', fontsize=12, fontweight='bold', color=C_PRIMARY)

    # Nœud initial
    init_c = patches.Circle((50, 120), 1.6, fc=C_DARK, ec=C_DARK, zorder=4)
    ax.add_patch(init_c)

    def draw_action(y, text, w=44, h=6, fc=C_PRIMARY_LIGHT, ec=C_PRIMARY):
        box = FancyBboxPatch((50-w/2, y-h/2), w, h, boxstyle="round,pad=0.5,rounding_size=1.5",
                             ec=ec, fc=fc, lw=1.4, zorder=3)
        ax.add_patch(box)
        ax.text(50, y, text, ha='center', va='center', fontsize=8.5, fontweight='medium', color=C_DARK, zorder=4)

    def draw_diamond(y, text):
        poly = patches.Polygon([[50, y+4.5], [60, y], [50, y-4.5], [40, y]],
                               closed=True, ec=C_ACCENT, fc="#FFF7ED", lw=1.5, zorder=3)
        ax.add_patch(poly)
        ax.text(50, y, text, ha='center', va='center', fontsize=7.8, fontweight='bold', color=C_ACCENT, zorder=4)

    def draw_down_arrow(y1, y2, x=50, label=""):
        ax.annotate('', xy=(x, y2), xytext=(x, y1),
                    arrowprops=dict(arrowstyle="->", color=C_DARK, lw=1.3), zorder=2)
        if label:
            ax.text(x+1.5, (y1+y2)/2, label, fontsize=7.8, fontweight='bold', color=C_DARK, zorder=5)

    # Enchaînement des étapes
    draw_down_arrow(118.4, 112)
    draw_action(109, "1. Sélectionner un circuit ou site patrimonial")

    draw_down_arrow(106, 99)
    draw_action(96, "2. Saisir visiteurs, date, créneau et téléphone (FormState)")

    draw_down_arrow(93, 86)
    draw_diamond(82, "Champs\nvalides ?")

    # Branche invalide
    ax.annotate('', xy=(50+22, 96), xytext=(60, 82),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=0,angleB=90,rad=3", color="#DC2626", lw=1.3), zorder=2)
    ax.text(63, 84, "[Non]", fontsize=8, fontweight='bold', color="#DC2626")
    ax.text(72, 90, "Afficher erreurs\nréactives (FormState)", fontsize=7.5, color="#DC2626", ha='left')

    # Branche valide
    draw_down_arrow(77.5, 71, label="[Oui]")
    draw_action(68, "3. Calculer montant total (Tarif x Effectif)")

    draw_down_arrow(65, 58)
    draw_diamond(54, "Mode de\nrèglement ?")

    # Branche Paiement Mobile Wave/OM (Gauche)
    ax.annotate('', xy=(26, 42), xytext=(40, 54),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=180,angleB=90,rad=3", color=C_PRIMARY, lw=1.3), zorder=2)
    ax.text(26, 49, "[Wave / OM]", fontsize=8, fontweight='bold', color=C_PRIMARY, ha='center')
    box_mob = FancyBboxPatch((8, 36), 36, 6, boxstyle="round,pad=0.5,rounding_size=1.5",
                             ec=C_PRIMARY, fc=C_PRIMARY_LIGHT, lw=1.3, zorder=3)
    ax.add_patch(box_mob)
    ax.text(26, 39, "Paiement instantané simulé\nStatut = CONFIRMEE", ha='center', va='center', fontsize=7.8, color=C_DARK, zorder=4)

    # Branche Guichet (Droite)
    ax.annotate('', xy=(74, 42), xytext=(60, 54),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=0,angleB=90,rad=3", color=C_ACCENT, lw=1.3), zorder=2)
    ax.text(74, 49, "[Guichet]", fontsize=8, fontweight='bold', color=C_ACCENT, ha='center')
    box_gui = FancyBboxPatch((56, 36), 36, 6, boxstyle="round,pad=0.5,rounding_size=1.5",
                             ec=C_ACCENT, fc=C_ACCENT_LIGHT, lw=1.3, zorder=3)
    ax.add_patch(box_gui)
    ax.text(74, 39, "Règlement différé sur site\nStatut = EN_ATTENTE", ha='center', va='center', fontsize=7.8, color=C_DARK, zorder=4)

    # Barre de synchronisation (Join)
    ax.annotate('', xy=(38, 29), xytext=(26, 36),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=-90,angleB=0,rad=3", color=C_DARK, lw=1.2), zorder=2)
    ax.annotate('', xy=(62, 29), xytext=(74, 36),
                arrowprops=dict(arrowstyle="->", connectionstyle="angle,angleA=-90,angleB=180,rad=3", color=C_DARK, lw=1.2), zorder=2)

    bar = patches.Rectangle((35, 28), 30, 1.6, fc=C_DARK, ec=C_DARK, zorder=4)
    ax.add_patch(bar)

    draw_down_arrow(28, 22)
    draw_action(18, "4. Générer code unique + Billet QR Code + Cache Offline")

    draw_down_arrow(15, 9)
    # Nœud final
    final_out = patches.Circle((50, 6), 2.2, fc="none", ec=C_DARK, lw=1.5, zorder=4)
    final_in = patches.Circle((50, 6), 1.4, fc=C_DARK, ec=C_DARK, zorder=4)
    ax.add_patch(final_out)
    ax.add_patch(final_in)
    ax.text(50, 1.5, "Billet délivré et stocké", ha='center', va='top', fontsize=8, fontweight='bold', color=C_PRIMARY)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_activity_booking.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_activity_booking.png généré")

# =============================================================================
# 3. DIAGRAMME DE SÉQUENCE SYSTÈME (RÉSERVATION & PAIEMENT)
# =============================================================================
def generate_sequence_booking():
    fig, ax = plt.subplots(figsize=(13, 9), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 97, "Figure 2.3 : Diagramme de Séquence Système — Réservation et Délivrance du Billet QR", 
            ha='center', va='top', fontsize=12, fontweight='bold', color=C_PRIMARY)

    # Entités / Lignes de vie
    entities = [
        (12, "Touriste\n(Client)"),
        (35, "UI Flutter\n(FormState)"),
        (58, "ReservationService\n(Client Dart)"),
        (80, "API Spring Boot\n(RestController)"),
        (94, "Aiven MySQL 8\n(Base Cloud SSL)")
    ]

    for x, name in entities:
        # Boîte supérieure
        box = FancyBboxPatch((x-6.5, 87), 13, 6, boxstyle="round,pad=0.3,rounding_size=1",
                             ec=C_PRIMARY, fc=C_PRIMARY_LIGHT, lw=1.2, zorder=3)
        ax.add_patch(box)
        ax.text(x, 90, name, ha='center', va='center', fontsize=7.5, fontweight='bold', color=C_DARK, zorder=4)
        # Ligne pointillée
        ax.plot([x, x], [87, 8], color="#94A3B8", linestyle="--", lw=1.2, zorder=1)

    # Barres d'activation
    activations = [
        (12, 12, 84),
        (35, 16, 82),
        (58, 22, 78),
        (80, 26, 75),
        (94, 28, 48),
        (94, 60, 72),
    ]
    for x, y1, y2 in activations:
        rect = patches.Rectangle((x-0.9, y1), 1.8, y2-y1, fc="#CBD5E1", ec="#64748B", lw=0.8, zorder=2)
        ax.add_patch(rect)

    # Messages chronologiques
    messages = [
        (12, 35, 82, "1. Saisir formulaire réservation & clique 'Réserver'", False),
        (35, 35, 78, "2. validate() [FormState]", True),
        (35, 58, 74, "3. saveReservation(dto)", False),
        (58, 80, 70, "4. POST /api/reservations (JSON)", False),
        (80, 94, 66, "5. INSERT INTO reservations (EN_ATTENTE)", False),
        (94, 80, 62, "6. Confirmation auto-increment & ID", True),
        (80, 58, 58, "7. HTTP 201 Created (ReservationDTO)", True),
        (58, 35, 54, "8. Réservation créée & calcul total", True),
        (12, 35, 50, "9. Choisit Wave/OM & valide paiement", False),
        (35, 58, 46, "10. updateStatutPaiement('CONFIRMEE')", False),
        (58, 80, 42, "11. PATCH /api/reservations/{id}/payer", False),
        (80, 94, 38, "12. UPDATE statut = 'CONFIRMEE'", False),
        (94, 80, 34, "13. OK 1 row updated", True),
        (80, 58, 30, "14. HTTP 200 OK (Statut mis à jour)", True),
        (58, 58, 26, "15. Mémoriser dans SharedPreferences (Offline)", True),
        (58, 35, 22, "16. Transmettre données complètes du billet", True),
        (35, 35, 18, "17. Générer QR Code dynamique crypté", True),
        (35, 12, 14, "18. Afficher TicketQRScreen avec code scannable", True)
    ]

    for x1, x2, y, label, is_return in messages:
        if x1 == x2: # Auto-message
            ax.annotate('', xy=(x1+1, y-2), xytext=(x1+1, y+1),
                        arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-1.2", color=C_PRIMARY, lw=1.2), zorder=3)
            ax.text(x1+4.5, y-0.5, label, fontsize=7.2, color=C_PRIMARY, fontweight='medium', va='center')
        else:
            style = "<--" if is_return else "-->"
            ls = "--" if is_return else "-"
            ax.annotate('', xy=(x2, y), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="->" if not is_return else "->", linestyle=ls, color=C_DARK, lw=1.2), zorder=3)
            mx = (x1 + x2) / 2
            ax.text(mx, y+1.2, label, ha='center', va='bottom', fontsize=7.2, color=C_DARK, zorder=5,
                    bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none", alpha=0.9))

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_sequence_booking.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_sequence_booking.png généré")

# =============================================================================
# 4. DIAGRAMME DE SÉQUENCE VALIDATION GUIDE & ANTI-REJEU
# =============================================================================
def generate_sequence_validation():
    fig, ax = plt.subplots(figsize=(13, 8.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 97, "Figure 2.4 : Diagramme de Séquence Système — Contrôle d'Accès et Validation Anti-Rejeu", 
            ha='center', va='top', fontsize=12, fontweight='bold', color=C_PRIMARY)

    entities = [
        (14, "Guide Officiel\n(Contrôleur)"),
        (38, "GuideDashboard\n(Flutter Mobile)"),
        (65, "GuideController\n(Spring Boot 3)"),
        (90, "MySQL 8 Aiven\n(Table reservations)")
    ]

    for x, name in entities:
        box = FancyBboxPatch((x-7.5, 87), 15, 6, boxstyle="round,pad=0.3,rounding_size=1",
                             ec=C_ACCENT, fc=C_ACCENT_LIGHT, lw=1.2, zorder=3)
        ax.add_patch(box)
        ax.text(x, 90, name, ha='center', va='center', fontsize=7.5, fontweight='bold', color=C_DARK, zorder=4)
        ax.plot([x, x], [87, 8], color="#94A3B8", linestyle="--", lw=1.2, zorder=1)

    # Cadre Alt (Alternative / Anti-rejeu)
    alt_box = FancyBboxPatch((28, 14), 68, 48, boxstyle="square,pad=0.5",
                             ec=C_BORDER, fc="#F8FAFC", lw=1.2, linestyle="-.", zorder=1)
    ax.add_patch(alt_box)
    ax.text(30, 60, "alt [Cas de contrôle anti-rejeu]", fontsize=8, fontweight='bold', color=C_PRIMARY, zorder=4)

    # Messages
    msgs = [
        (14, 38, 82, "1. Saisie PIN '2026' -> Déverrouillage Espace Guide", False),
        (14, 38, 75, "2. Scanne QR Code ou saisit code billet 'CAS-RES-XXXX'", False),
        (38, 65, 68, "3. POST /api/guide/validate/{code}", False),
        (65, 90, 64, "4. findByCode(code)", False),
        (90, 65, 60, "5. Données de réservation retournées", True),
    ]
    for x1, x2, y, label, is_ret in msgs:
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="->", linestyle="--" if is_ret else "-", color=C_DARK, lw=1.2), zorder=3)
        ax.text((x1+x2)/2, y+1.2, label, ha='center', va='bottom', fontsize=7.3, color=C_DARK,
                bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.9))

    # Cas 1 : Déjà utilisé (Anti-rejeu)
    ax.text(32, 53, "[statut == UTILISEE] — Tentative de réutilisation frauduleuse", fontsize=7.5, fontweight='bold', color="#DC2626")
    ax.annotate('', xy=(38, 47), xytext=(65, 47),
                arrowprops=dict(arrowstyle="->", linestyle="--", color="#DC2626", lw=1.3), zorder=3)
    ax.text(51.5, 48.5, "HTTP 409 Conflict : 'Billet déjà validé (anti-rejeu)'", ha='center', fontsize=7.2, color="#DC2626", fontweight='bold')
    ax.annotate('', xy=(14, 43), xytext=(38, 43),
                arrowprops=dict(arrowstyle="->", linestyle="--", color="#DC2626", lw=1.3), zorder=3)
    ax.text(26, 44.5, "Alerte Rouge : Billet Refusé (Doublon)", ha='center', fontsize=7.2, color="#DC2626", fontweight='bold')

    # Ligne séparatrice Alt
    ax.plot([28, 96], [39, 39], color="#CBD5E1", linestyle="--", lw=1, zorder=2)

    # Cas 2 : Valide
    ax.text(32, 35, "[statut == CONFIRMEE] — Premier passage valide", fontsize=7.5, fontweight='bold', color=C_SUCCESS)
    ax.annotate('', xy=(90, 31), xytext=(65, 31),
                arrowprops=dict(arrowstyle="->", color=C_SUCCESS, lw=1.3), zorder=3)
    ax.text(77.5, 32.5, "UPDATE statut='UTILISEE', date_scan=NOW()", ha='center', fontsize=7.2, color=C_SUCCESS)
    ax.annotate('', xy=(38, 25), xytext=(65, 25),
                arrowprops=dict(arrowstyle="->", linestyle="--", color=C_SUCCESS, lw=1.3), zorder=3)
    ax.text(51.5, 26.5, "HTTP 200 OK : {status: 'SUCCESS', touriste, effectif}", ha='center', fontsize=7.2, color=C_SUCCESS)
    ax.annotate('', xy=(14, 19), xytext=(38, 19),
                arrowprops=dict(arrowstyle="->", linestyle="--", color=C_SUCCESS, lw=1.3), zorder=3)
    ax.text(26, 20.5, "Écran Vert : 'Entrée Validée' + MAJ Caisse", ha='center', fontsize=7.2, color=C_SUCCESS, fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_sequence_validation.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_sequence_validation.png généré")

# =============================================================================
# 5. DIAGRAMME D'ÉTATS-TRANSITIONS DE LA RÉSERVATION
# =============================================================================
def generate_state_machine():
    fig, ax = plt.subplots(figsize=(11, 7), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 70)
    ax.axis('off')

    ax.text(50, 67, "Figure 2.5 : Diagramme d'États-Transitions du Cycle de Vie d'une Réservation", 
            ha='center', va='top', fontsize=12, fontweight='bold', color=C_PRIMARY)

    # Nœud initial
    init_c = patches.Circle((8, 48), 1.6, fc=C_DARK, ec=C_DARK, zorder=4)
    ax.add_patch(init_c)

    def draw_state(x, y, name, desc="", w=22, h=8.5, ec=C_PRIMARY, fc=C_PRIMARY_LIGHT):
        box = FancyBboxPatch((x-w/2, y-h/2), w, h, boxstyle="round,pad=0.5,rounding_size=2",
                             ec=ec, fc=fc, lw=1.4, zorder=3)
        ax.add_patch(box)
        ax.text(x, y+1.5, name, ha='center', va='center', fontsize=8.5, fontweight='bold', color=C_DARK, zorder=4)
        if desc:
            ax.text(x, y-1.8, desc, ha='center', va='center', fontsize=7, color="#475569", zorder=4)

    draw_state(32, 48, "EN_ATTENTE", "Créée avec règlement\ndifféré au guichet", ec=C_ACCENT, fc=C_ACCENT_LIGHT)
    draw_state(65, 48, "CONFIRMEE", "Paiement Wave/OM validé\nou encaissé au guichet", ec=C_BLUE, fc=C_BLUE_LIGHT)
    draw_state(65, 18, "UTILISEE", "Billet scanné par Guide\n[Verrou anti-rejeu actif]", ec=C_SUCCESS, fc="#DCFCE7")
    draw_state(32, 18, "ANNULEE", "Réservation révoquée\navant la visite", ec="#DC2626", fc="#FEE2E2")

    # Transitions
    def draw_trans(p1, p2, label, rad=0.0, color=C_DARK):
        ax.annotate('', xy=p2, xytext=p1,
                    arrowprops=dict(arrowstyle="->", connectionstyle=f"arc3,rad={rad}", color=color, lw=1.3), zorder=2)
        mx = (p1[0] + p2[0])/2
        my = (p1[1] + p2[1])/2 + (3 if rad >= 0 else -3)
        ax.text(mx, my, label, ha='center', va='center', fontsize=7.2, fontweight='medium', color=color,
                bbox=dict(boxstyle="square,pad=0.2", fc="white", ec="none", alpha=0.9), zorder=5)

    # Initial -> EN_ATTENTE
    draw_trans((9.6, 48), (21, 48), "choisirGuichet()")

    # Initial -> CONFIRMEE (Paiement direct Wave/OM)
    ax.annotate('', xy=(65, 52.5), xytext=(8, 49.6),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.25", color=C_BLUE, lw=1.3), zorder=2)
    ax.text(36, 62, "payerMobile(Wave/OM) [Succès]", ha='center', fontsize=7.2, fontweight='medium', color=C_BLUE,
            bbox=dict(boxstyle="square,pad=0.2", fc="white", ec="none", alpha=0.9), zorder=5)

    # EN_ATTENTE -> CONFIRMEE (Règlement sur place)
    draw_trans((43, 48), (54, 48), "encaisserGuichet()", rad=0)

    # EN_ATTENTE -> ANNULEE
    draw_trans((32, 43.5), (32, 22.5), "annulerAvantDate()", color="#DC2626")

    # CONFIRMEE -> ANNULEE
    draw_trans((56, 44), (43, 22), "demandeRemboursement()", color="#DC2626")

    # CONFIRMEE -> UTILISEE
    draw_trans((65, 43.5), (65, 22.5), "scannerBilletParGuide()\n[Contrôle anti-rejeu OK]", color=C_SUCCESS)

    # Nœud final depuis UTILISEE
    final_out = patches.Circle((88, 18), 2.2, fc="none", ec=C_DARK, lw=1.5, zorder=4)
    final_in = patches.Circle((88, 18), 1.4, fc=C_DARK, ec=C_DARK, zorder=4)
    ax.add_patch(final_out)
    ax.add_patch(final_in)
    draw_trans((76, 18), (85.8, 18), "Archivage audit")

    # Nœud final depuis ANNULEE
    final_out2 = patches.Circle((10, 18), 2.2, fc="none", ec=C_DARK, lw=1.5, zorder=4)
    final_in2 = patches.Circle((10, 18), 1.4, fc=C_DARK, ec=C_DARK, zorder=4)
    ax.add_patch(final_out2)
    ax.add_patch(final_in2)
    draw_trans((21, 18), (12.2, 18), "Clôture")

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_state_machine.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_state_machine.png généré")

# =============================================================================
# 6. ARCHITECTURE 3-TIERS & DÉPLOIEMENT CLOUD (DEPLOYMENT DIAGRAM)
# =============================================================================
def generate_architecture_3tiers():
    fig, ax = plt.subplots(figsize=(13, 9.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 97, "Figure 3.1 : Architecture Logicielle 3-Tiers et Déploiement Cloud Sécurisé", 
            ha='center', va='top', fontsize=12, fontweight='bold', color=C_PRIMARY)

    def draw_node_3d(x, y, w, h, title, sub="", fc="#FFFFFF", ec=C_PRIMARY):
        d = 2.5
        # Face supérieure
        top = patches.Polygon([[x, y+h], [x+d, y+h+d], [x+w+d, y+h+d], [x+w, y+h]],
                              closed=True, fc="#CBD5E1", ec=ec, lw=1.2, zorder=2)
        ax.add_patch(top)
        # Face droite
        right = patches.Polygon([[x+w, y], [x+w+d, y+d], [x+w+d, y+h+d], [x+w, y+h]],
                                closed=True, fc="#94A3B8", ec=ec, lw=1.2, zorder=2)
        ax.add_patch(right)
        # Face principale
        front = patches.Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.4, zorder=3)
        ax.add_patch(front)
        ax.text(x+w/2, y+h-3, f"«device»\n{title}", ha='center', va='top', fontsize=8.5, fontweight='bold', color=C_DARK, zorder=4)
        if sub:
            ax.text(x+w/2, y+h-8, sub, ha='center', va='top', fontsize=7.2, color="#64748B", style='italic', zorder=4)

    # 1. Tiers Présentation (Clients)
    draw_node_3d(4, 18, 26, 68, "Terminaux Utilisateurs", "Android APK & Navigateurs Web", fc="#F8FAFC", ec=C_BLUE)

    # Composants dans le client
    def draw_component(x, y, w, h, name, tech="", fc="white", ec=C_BORDER):
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.2", ec=ec, fc=fc, lw=1.1, zorder=5)
        ax.add_patch(box)
        # Onglets de composant UML
        ax.add_patch(patches.Rectangle((x-1.5, y+h-2.5), 2.5, 1.2, fc=fc, ec=ec, lw=0.9, zorder=6))
        ax.add_patch(patches.Rectangle((x-1.5, y+h-4.8), 2.5, 1.2, fc=fc, ec=ec, lw=0.9, zorder=6))
        ax.text(x+w/2, y+h/2+0.8, f"«component»\n{name}", ha='center', va='center', fontsize=7.2, fontweight='bold', color=C_DARK, zorder=7)
        if tech:
            ax.text(x+w/2, y+1.8, tech, ha='center', va='center', fontsize=6.5, color="#64748B", zorder=7)

    draw_component(6.5, 62, 21, 10, "Application Mobile", "Flutter 3.x / Dart Native", fc=C_BLUE_LIGHT, ec=C_BLUE)
    draw_component(6.5, 48, 21, 10, "Application Web SPA", "Flutter Web / CanvasKit", fc=C_BLUE_LIGHT, ec=C_BLUE)
    draw_component(6.5, 30, 21, 13, "Stockage Local Persistant", "SharedPreferences / JSON\n[Résilience Hors-Ligne]", fc="#FEF3C7", ec=C_WARN)

    # 2. Tiers Logique Métier (Render PaaS)
    draw_node_3d(37, 18, 30, 68, "Cloud PaaS Render", "Cluster Conteneurisé Linux", fc="#F8FAFC", ec=C_PRIMARY)

    # Nginx
    draw_component(40, 62, 24, 12, "Reverse Proxy Nginx", "Nginx Alpine / TLS 1.3\nSNI: proxy_ssl_server_name", fc=C_PRIMARY_LIGHT, ec=C_PRIMARY)

    # Docker Conteneur Spring Boot
    box_dock = FancyBboxPatch((39, 23), 26, 33, boxstyle="round,pad=0.3,rounding_size=1",
                              ec=C_PRIMARY, fc="#F0FDF4", lw=1.3, zorder=4)
    ax.add_patch(box_dock)
    ax.text(52, 53, "«container» Docker Engine\n(JRE 21 OpenJDK)", ha='center', fontsize=7.5, fontweight='bold', color=C_PRIMARY, zorder=5)

    draw_component(41, 38, 22, 10, "Spring Boot 3.2.5 REST", "Contrôleurs & Services Métier", fc="white", ec=C_PRIMARY)
    draw_component(41, 26, 22, 9, "Spring Data JPA / ORM", "Hibernate & Pools HikariCP", fc="white", ec=C_PRIMARY)

    # 3. Tiers Données (Aiven Cloud MySQL)
    draw_node_3d(74, 18, 22, 68, "Cloud Database Aiven", "Cluster Managé Haute Dispo", fc="#F8FAFC", ec=C_ACCENT)

    # Base de données
    box_db = FancyBboxPatch((76, 35), 18, 38, boxstyle="round,pad=0.3,rounding_size=1",
                            ec=C_ACCENT, fc=C_ACCENT_LIGHT, lw=1.3, zorder=4)
    ax.add_patch(box_db)
    ax.text(85, 70, "«executionEnvironment»\nMySQL 8.0 Engine", ha='center', fontsize=7.5, fontweight='bold', color=C_ACCENT, zorder=5)

    # Tables SGBD
    tables = ["sites_patrimoniaux", "reservations", "utilisateurs", "avis_clients", "comptes_mobiles"]
    for i, t in enumerate(tables):
        ax.add_patch(patches.Rectangle((78, 62 - i*6), 14, 4.5, fc="white", ec=C_ACCENT, lw=0.9, zorder=6))
        ax.text(85, 64.2 - i*6, f"table: {t}", ha='center', va='center', fontsize=6.8, color=C_DARK, zorder=7)

    # Flux de communication réseau
    # HTTPS
    ax.annotate('', xy=(40, 68), xytext=(27.5, 68),
                arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.6), zorder=8)
    ax.text(33.5, 70.5, "HTTPS / TLS 1.3\nPort 443 (JSON)", ha='center', fontsize=7.2, fontweight='bold', color=C_BLUE,
            bbox=dict(boxstyle="square,pad=0.2", fc="white", ec="none", alpha=0.9))

    # Nginx -> Spring Boot interne
    ax.annotate('', xy=(52, 48), xytext=(52, 62),
                arrowprops=dict(arrowstyle="->", color=C_PRIMARY, lw=1.4), zorder=8)
    ax.text(55, 55, "Routage local\nPort 8080", fontsize=7, color=C_PRIMARY)

    # Spring Boot -> MySQL SSL
    ax.annotate('', xy=(76, 50), xytext=(63, 50),
                arrowprops=dict(arrowstyle="->", color=C_ACCENT, lw=1.6), zorder=8)
    ax.text(69.5, 52.5, "Tunnel JDBC SSL\nPort 11504", ha='center', fontsize=7.2, fontweight='bold', color=C_ACCENT,
            bbox=dict(boxstyle="square,pad=0.2", fc="white", ec="none", alpha=0.9))

    # Légende en bas
    leg_box = FancyBboxPatch((15, 6), 70, 7.5, boxstyle="round,pad=0.2,rounding_size=1",
                             ec=C_BORDER, fc="#F8FAFC", lw=1, zorder=3)
    ax.add_patch(leg_box)
    ax.text(50, 11, "Garanties d'Architecture en Génie Logiciel :", ha='center', fontsize=7.8, fontweight='bold', color=C_DARK, zorder=4)
    ax.text(50, 8, "• Découplage strict 3-Tiers  • Résilience Offline-First (SharedPreferences)  • Chiffrement SSL/TLS de bout en bout",
            ha='center', fontsize=7.2, color="#475569", zorder=4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_architecture_3tiers.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_architecture_3tiers.png généré")

# =============================================================================
# 7. DIAGRAMME DE CLASSES MÉTIER (DOMAIN CLASS DIAGRAM)
# =============================================================================
def generate_class_diagram():
    fig, ax = plt.subplots(figsize=(14, 10), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 97, "Figure 3.4 : Diagramme de Classes Métier Orienté Objet (Modèle de Domaine)", 
            ha='center', va='top', fontsize=12, fontweight='bold', color=C_PRIMARY)

    def draw_uml_class(x, y, w, h, name, attrs, methods, ec=C_PRIMARY, fc="#FFFFFF"):
        # Boîte englobante
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", ec=ec, fc=fc, lw=1.4, zorder=2)
        ax.add_patch(box)
        # En-tête
        header_h = 4.5
        ax.add_patch(patches.Rectangle((x, y+h-header_h), w, header_h, fc=ec, ec=ec, zorder=3))
        ax.text(x+w/2, y+h-header_h/2, name, ha='center', va='center', fontsize=8, fontweight='bold', color="white", zorder=4)

        # Ligne de séparation attributs
        attr_h = len(attrs) * 2.2 + 2
        ax.plot([x, x+w], [y+h-header_h-attr_h, y+h-header_h-attr_h], color=ec, lw=1, zorder=3)

        # Affichage attributs
        curr_y = y + h - header_h - 2
        for a in attrs:
            ax.text(x+1.5, curr_y, a, fontsize=6.8, fontfamily='monospace', color=C_DARK, zorder=4)
            curr_y -= 2.2

        # Affichage méthodes
        curr_y = y + h - header_h - attr_h - 2
        for m in methods:
            ax.text(x+1.5, curr_y, m, fontsize=6.8, fontfamily='monospace', color="#0F766E", zorder=4)
            curr_y -= 2.2

    # Classe SitePatrimonial
    attrs_site = [
        "- id : Long",
        "- nom : String",
        "- categorie : String",
        "- latitude : Double",
        "- longitude : Double",
        "- prixUnitaire : Double",
        "- capaciteMax : Integer",
        "- heureOuverture : LocalTime"
    ]
    methods_site = [
        "+ calculerDistance(lat, lon) : Double",
        "+ verifierDisponibilite(date) : Boolean",
        "+ getPrixTotal(nbPersonnes) : Double"
    ]
    draw_uml_class(5, 52, 28, 38, "SitePatrimonial", attrs_site, methods_site, ec=C_PRIMARY)

    # Classe Reservation
    attrs_res = [
        "- id : Long",
        "- code : String [UNIQUE]",
        "- dateReservation : LocalDate",
        "- nbPersonnes : Integer",
        "- montantTotal : Double",
        "- statut : StatutReservation",
        "- modePaiement : ModePaiement",
        "- dateValidation : LocalDateTime"
    ]
    methods_res = [
        "+ validerParGuide() : Boolean",
        "+ estUtilisee() : Boolean",
        "+ genererPayloadQrCode() : String",
        "+ annuler() : Void"
    ]
    draw_uml_class(40, 50, 30, 40, "Reservation", attrs_res, methods_res, ec=C_ACCENT)

    # Classe Utilisateur
    attrs_user = [
        "- id : Long",
        "- nom : String",
        "- prenom : String",
        "- email : String [UNIQUE]",
        "- telephone : String",
        "- motDePasseHash : String",
        "- role : RoleUtilisateur",
        "- dateInscription : LocalDateTime"
    ]
    methods_user = [
        "+ verifierMotDePasse(pwd) : Boolean",
        "+ getNomComplet() : String",
        "+ aLeRole(role) : Boolean"
    ]
    draw_uml_class(75, 52, 22, 38, "Utilisateur", attrs_user, methods_user, ec=C_BLUE)

    # Classe Avis
    attrs_avis = [
        "- id : Long",
        "- note : Integer [1..5]",
        "- commentaire : String",
        "- datePublication : LocalDateTime"
    ]
    methods_avis = [
        "+ getNoteFormattee() : String"
    ]
    draw_uml_class(5, 12, 28, 22, "Avis", attrs_avis, methods_avis, ec="#64748B")

    # Énumération StatutReservation
    def draw_enum(x, y, w, h, name, vals):
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", ec="#CBD5E1", fc="#F8FAFC", lw=1.2, zorder=2)
        ax.add_patch(box)
        ax.text(x+w/2, y+h-2.5, f"«enumeration»\n{name}", ha='center', va='center', fontsize=7.2, fontweight='bold', color=C_DARK, zorder=4)
        ax.plot([x, x+w], [y+h-5, y+h-5], color="#CBD5E1", lw=1, zorder=3)
        curr = y + h - 7
        for v in vals:
            ax.text(x+w/2, curr, v, ha='center', fontsize=6.8, fontfamily='monospace', color="#334155", zorder=4)
            curr -= 2.2

    draw_enum(40, 18, 14, 18, "StatutReservation", ["EN_ATTENTE", "CONFIRMEE", "UTILISEE", "ANNULEE"])
    draw_enum(56, 18, 14, 18, "ModePaiement", ["WAVE", "ORANGE_MONEY", "GUICHET_ESPECES"])

    # Associations
    # SitePatrimonial 1 <--> 0..* Reservation
    ax.plot([33, 40], [70, 70], color=C_DARK, lw=1.4, zorder=3)
    ax.text(34, 71.5, "1", fontsize=7.5, fontweight='bold')
    ax.text(38, 71.5, "0..*", fontsize=7.5, fontweight='bold')
    ax.text(36.5, 68, "concerne >", fontsize=7, color="#475569", ha='center')

    # Reservation 0..* <--> 1 Utilisateur
    ax.plot([70, 75], [70, 70], color=C_DARK, lw=1.4, zorder=3)
    ax.text(71, 71.5, "0..*", fontsize=7.5, fontweight='bold')
    ax.text(74, 71.5, "1", fontsize=7.5, fontweight='bold')
    ax.text(72.5, 68, "< effectue", fontsize=7, color="#475569", ha='center')

    # SitePatrimonial 1 <--> 0..* Avis
    ax.plot([19, 19], [52, 34], color=C_DARK, lw=1.4, zorder=3)
    ax.text(20, 50, "1", fontsize=7.5, fontweight='bold')
    ax.text(20, 36, "0..*", fontsize=7.5, fontweight='bold')
    ax.text(14, 43, "évalué par", fontsize=7, color="#475569", va='center')

    # Utilisateur 1 <--> 0..* Avis
    ax.annotate('', xy=(33, 23), xytext=(75, 52),
                arrowprops=dict(arrowstyle="-", color=C_DARK, lw=1.3), zorder=2)
    ax.text(70, 48, "1", fontsize=7.5, fontweight='bold')
    ax.text(35, 25, "0..*", fontsize=7.5, fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_class_diagram.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_class_diagram.png généré")

# =============================================================================
# 8. DIAGRAMME DE COMPOSANTS
# =============================================================================
def generate_components_diagram():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 80)
    ax.axis('off')

    ax.text(50, 77, "Figure 3.2 : Diagramme de Composants du Système Distribué", 
            ha='center', va='top', fontsize=12, fontweight='bold', color=C_PRIMARY)

    def draw_cmp(x, y, w, h, name, sub="", ec=C_PRIMARY, fc=C_PRIMARY_LIGHT):
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.2", ec=ec, fc=fc, lw=1.3, zorder=3)
        ax.add_patch(box)
        # 2 petits rectangles d'oreille UML
        ax.add_patch(patches.Rectangle((x-1.5, y+h-2.5), 2.5, 1.2, fc=fc, ec=ec, lw=0.9, zorder=4))
        ax.add_patch(patches.Rectangle((x-1.5, y+h-4.8), 2.5, 1.2, fc=fc, ec=ec, lw=0.9, zorder=4))
        ax.text(x+w/2, y+h/2+1, f"«component»\n{name}", ha='center', va='center', fontsize=7.5, fontweight='bold', color=C_DARK, zorder=5)
        if sub:
            ax.text(x+w/2, y+2, sub, ha='center', va='center', fontsize=6.8, color="#475569", zorder=5)

    # Package Client Flutter
    box_cli = FancyBboxPatch((4, 8), 42, 62, boxstyle="round,pad=0.5,rounding_size=1.5",
                             ec=C_BLUE, fc="#F0F9FF", lw=1.4, zorder=1)
    ax.add_patch(box_cli)
    ax.text(25, 67, "«subsystem» Client Flutter Multiplateforme", ha='center', fontsize=8.5, fontweight='bold', color=C_BLUE, zorder=2)

    draw_cmp(8, 51, 34, 11, "Catalog & Explore Module", "Haversine & Filtres", ec=C_BLUE, fc="white")
    draw_cmp(8, 36, 34, 11, "Booking & Payment Module", "FormState & Simulation Wave/OM", ec=C_BLUE, fc="white")
    draw_cmp(8, 21, 34, 11, "Guide Dashboard & Scan Module", "Décodage QR & Audit Caisse", ec=C_BLUE, fc="white")
    draw_cmp(8, 11, 34, 7.5, "Local Cache Manager", "SharedPreferences (Offline-First)", ec=C_WARN, fc="#FFFBEB")

    # Package Backend Spring Boot
    box_srv = FancyBboxPatch((54, 8), 42, 62, boxstyle="round,pad=0.5,rounding_size=1.5",
                             ec=C_PRIMARY, fc="#F0FDF4", lw=1.4, zorder=1)
    ax.add_patch(box_srv)
    ax.text(75, 67, "«subsystem» Backend REST Spring Boot 3", ha='center', fontsize=8.5, fontweight='bold', color=C_PRIMARY, zorder=2)

    draw_cmp(58, 51, 34, 11, "REST Controllers Layer", "@RestController, CORS & Validation", ec=C_PRIMARY, fc="white")
    draw_cmp(58, 36, 34, 11, "Business Service Layer", "Règles métier, Tarifs & Anti-Rejeu", ec=C_PRIMARY, fc="white")
    draw_cmp(58, 21, 34, 11, "Data Access Layer (JPA)", "Spring Data JPA & Repositories", ec=C_PRIMARY, fc="white")
    draw_cmp(58, 11, 34, 7.5, "Global Exception Handler", "@ControllerAdvice & DTOs Erreurs", ec="#DC2626", fc="#FEF2F2")

    # Connecteurs / Interfaces
    # Interface REST
    ax.annotate('', xy=(58, 56.5), xytext=(42, 56.5),
                arrowprops=dict(arrowstyle="->", color=C_DARK, lw=1.5), zorder=4)
    # Symbole Lollipop / Socket
    circle = patches.Circle((50, 56.5), 1.6, ec=C_PRIMARY, fc="white", lw=1.3, zorder=5)
    ax.add_patch(circle)
    ax.text(50, 60, "API REST (JSON / HTTPS)", ha='center', fontsize=7.2, fontweight='bold', color=C_PRIMARY)

    # Flux internes backend
    ax.annotate('', xy=(75, 47), xytext=(75, 51),
                arrowprops=dict(arrowstyle="->", color=C_PRIMARY, lw=1.3), zorder=4)
    ax.annotate('', xy=(75, 32), xytext=(75, 36),
                arrowprops=dict(arrowstyle="->", color=C_PRIMARY, lw=1.3), zorder=4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uml_components.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("[OK] uml_components.png généré")


if __name__ == "__main__":
    generate_use_case_diagram()
    generate_activity_diagram()
    generate_sequence_booking()
    generate_sequence_validation()
    generate_state_machine()
    generate_architecture_3tiers()
    generate_class_diagram()
    generate_components_diagram()
    print("[ALL DONE] Tous les diagrammes UML ont été générés avec succès !")
