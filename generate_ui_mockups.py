"""
Générateur de mockups mobiles haute fidélité pour les écrans clés de l'application Flutter :
1. Fiche Détail Site Patrimonial (Île de Carabane)
2. Formulaire de Réservation Réactif (FormState & Paiement Wave/OM)
3. Billet Électronique QR Code Sécurisé
4. Espace Guide Officiel & Audit de Caisse
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = "assets/illustrations"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Couleurs UI officielles (Material 3 Casamance)
C_PRIMARY = (20, 92, 66)       # Vert Casamance #145C42
C_PRIMARY_LIGHT = (232, 244, 240) # Vert clair pastel
C_ACCENT = (200, 117, 77)      # Ocre #C8754D
C_BG = (248, 250, 249)         # Blanc cassé
C_SURFACE = (255, 255, 255)    # Carte blanche
C_TEXT = (30, 41, 59)          # Anthracite #1E293B
C_DARK = (30, 41, 59)          # Anthracite foncé
C_MUTED = (100, 116, 139)      # Gris texte
C_BORDER = (226, 232, 240)     # Gris clair
C_SUCCESS = (22, 163, 74)      # Vert validation #16A34A
C_BLUE = (2, 132, 199)         # Bleu Wave

def get_fonts():
    try:
        f_title = ImageFont.truetype("arialbd.ttf", 20)
        f_sub = ImageFont.truetype("arialbd.ttf", 15)
        f_body = ImageFont.truetype("arial.ttf", 13)
        f_bold = ImageFont.truetype("arialbd.ttf", 13)
        f_small = ImageFont.truetype("arial.ttf", 11)
        f_badge = ImageFont.truetype("arialbd.ttf", 11)
    except:
        f_title = ImageFont.load_default()
        f_sub = f_title
        f_body = f_title
        f_bold = f_title
        f_small = f_title
        f_badge = f_title
    return f_title, f_sub, f_body, f_bold, f_small, f_badge

def create_phone_frame(title="Casamance Tourisme"):
    w, h = 390, 800
    img = Image.new("RGB", (w, h), C_BG)
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_body, f_bold, f_small, f_badge = get_fonts()

    # Barre de statut
    draw.rectangle([0, 0, w, 28], fill=(15, 75, 54))
    draw.text((18, 7), "09:41", fill="white", font=f_small)
    draw.text((w-65, 7), "4G  100%", fill="white", font=f_small)

    # AppBar Material 3
    draw.rectangle([0, 28, w, 82], fill=C_PRIMARY)
    draw.text((20, 44), "<", fill="white", font=f_title)
    draw.text((55, 46), title, fill="white", font=f_sub)

    # Barre de navigation inférieure
    draw.rectangle([0, h-60, w, h], fill=C_SURFACE)
    draw.line([0, h-60, w, h-60], fill=C_BORDER, width=1)
    
    tabs = ["Catalogue", "Favoris", "Billets", "Guide"]
    for i, t in enumerate(tabs):
        tx = i * (w // 4) + (w // 8)
        col = C_PRIMARY if i==0 else C_MUTED
        draw.text((tx, h-35), t, fill=col, font=f_small, anchor="mm")
        draw.ellipse([tx-4, h-48, tx+4, h-40], fill=col)

    return img, draw

# -----------------------------------------------------------------------------
# 1. SCREEN: DÉTAIL DU SITE PATRIMONIAL (CARABANE)
# -----------------------------------------------------------------------------
def make_site_details():
    img, draw = create_phone_frame("Détail du Site")
    w, h = img.size
    f_title, f_sub, f_body, f_bold, f_small, f_badge = get_fonts()

    # Photo d'en-tête (Carabane)
    photo_path = "assets/images/casamance/carabane_pirogue_panorama.jpg"
    if os.path.exists(photo_path):
        p_img = Image.open(photo_path).resize((w, 200), Image.Resampling.LANCZOS)
        img.paste(p_img, (0, 82))
    else:
        draw.rectangle([0, 82, w, 282], fill=(40, 110, 85))

    # Badge Catégorie
    draw.rounded_rectangle([20, 250, 140, 274], radius=6, fill=C_PRIMARY)
    draw.text((32, 254), "Site Historique & Écotourisme", fill="white", font=f_small)

    # Titre et Note
    draw.text((20, 295), "Île de Carabane", fill=C_TEXT, font=f_title)
    draw.text((20, 325), "★ 4.9 (128 avis vérifiés)", fill=C_ACCENT, font=f_bold)
    draw.text((w-130, 325), "5 000 FCFA / pers", fill=C_PRIMARY, font=f_bold)

    # Carte d'info distance Haversine
    draw.rounded_rectangle([20, 355, w-20, 415], radius=8, fill=C_SURFACE, outline=C_BORDER)
    draw.text((32, 365), "Distance géodésique (Haversine) :", fill=C_MUTED, font=f_small)
    draw.text((32, 385), "📍 48.2 km de votre position (Ziguinchor)", fill=C_TEXT, font=f_bold)

    # Description
    draw.text((20, 430), "À propos de la visite", fill=C_TEXT, font=f_sub)
    desc = (
        "Carabane est la première colonie française de Casamance.\n"
        "Découvrez l'église bretonne historique du XIXe siècle,\n"
        "le cimetière colonial avec la tombe du capitaine Protet,\n"
        "les plages sauvages et une traversée en pirogue à travers\n"
        "les mangroves légendaires du fleuve Casamance."
    )
    draw.text((20, 455), desc, fill=C_TEXT, font=f_body, spacing=4)

    # Inclus dans la visite
    draw.rounded_rectangle([20, 560, w-20, 640], radius=8, fill=(240, 249, 245), outline=C_PRIMARY)
    draw.text((32, 570), "Inclus dans l'expérience :", fill=C_PRIMARY, font=f_bold)
    draw.text((32, 592), "✓ Traversée sécurisée A/R en pirogue", fill=C_TEXT, font=f_small)
    draw.text((32, 612), "✓ Guide local certifié & Billet QR Code officiel", fill=C_TEXT, font=f_small)

    # Bouton Réserver
    draw.rounded_rectangle([20, 665, w-20, 715], radius=10, fill=C_PRIMARY)
    draw.text((w//2, 690), "RÉSERVER MA VISITE", fill="white", font=f_bold, anchor="mm")

    img.save(os.path.join(OUTPUT_DIR, "ui_site_details.png"))
    print("[OK] ui_site_details.png généré")

# -----------------------------------------------------------------------------
# 2. SCREEN: FORMULAIRE DE RÉSERVATION (FORMSTATE)
# -----------------------------------------------------------------------------
def make_booking_form():
    img, draw = create_phone_frame("Réservation — Carabane")
    w, h = img.size
    f_title, f_sub, f_body, f_bold, f_small, f_badge = get_fonts()

    # En-tête récapitulatif
    draw.rounded_rectangle([20, 95, w-20, 160], radius=8, fill=C_SURFACE, outline=C_BORDER)
    draw.text((32, 105), "Circuit sélectionné :", fill=C_MUTED, font=f_small)
    draw.text((32, 122), "Île de Carabane (Visite Guidée)", fill=C_PRIMARY, font=f_bold)
    draw.text((32, 140), "Tarif unitaire : 5 000 FCFA", fill=C_ACCENT, font=f_small)

    # Champ Visiteurs
    draw.text((20, 175), "Nombre de visiteurs :", fill=C_TEXT, font=f_bold)
    draw.rounded_rectangle([20, 195, w-20, 240], radius=6, fill=C_SURFACE, outline=C_PRIMARY, width=2)
    draw.text((35, 210), "2 personnes", fill=C_TEXT, font=f_body)
    draw.text((w-45, 210), "▼", fill=C_MUTED, font=f_small)

    # Champ Date
    draw.text((20, 255), "Date de la visite :", fill=C_TEXT, font=f_bold)
    draw.rounded_rectangle([20, 275, w-20, 320], radius=6, fill=C_SURFACE, outline=C_PRIMARY, width=2)
    draw.text((35, 290), "Samedi 12 Décembre 2026", fill=C_TEXT, font=f_body)
    draw.text((w-45, 290), "📅", fill=C_PRIMARY, font=f_small)

    # Champ Coordonnées
    draw.text((20, 335), "Nom et Téléphone du contact :", fill=C_TEXT, font=f_bold)
    draw.rounded_rectangle([20, 355, w-20, 400], radius=6, fill=C_SURFACE, outline=C_BORDER)
    draw.text((35, 370), "Moussa DIOP (+221 77 123 45 67)", fill=C_TEXT, font=f_body)

    # Choix mode de paiement
    draw.text((20, 420), "Mode de règlement :", fill=C_TEXT, font=f_sub)
    
    # Option Wave
    draw.rounded_rectangle([20, 445, w-20, 495], radius=8, fill=(240, 249, 255), outline=C_BLUE, width=2)
    draw.ellipse([32, 462, 48, 478], fill=C_BLUE)
    draw.text((60, 460), "Wave Mobile Money (Simulé)", fill=C_TEXT, font=f_bold)
    draw.text((60, 477), "Confirmation et billet instantanés", fill=C_MUTED, font=f_small)
    draw.text((w-55, 468), "◉", fill=C_BLUE, font=f_bold)

    # Option Guichet
    draw.rounded_rectangle([20, 505, w-20, 555], radius=8, fill=C_SURFACE, outline=C_BORDER)
    draw.ellipse([32, 522, 48, 538], fill=(220, 225, 230))
    draw.text((60, 520), "Règlement au Guichet (Espèces)", fill=C_TEXT, font=f_bold)
    draw.text((60, 537), "Statut EN_ATTENTE jusqu'à l'entrée", fill=C_MUTED, font=f_small)
    draw.text((w-55, 528), "○", fill=C_MUTED, font=f_bold)

    # Total calculé réactif
    draw.rounded_rectangle([20, 575, w-20, 635], radius=8, fill=(254, 243, 199), outline=C_ACCENT)
    draw.text((35, 588), "Montant total à régler :", fill=C_ACCENT, font=f_small)
    draw.text((35, 606), "10 000 FCFA (2 x 5 000 FCFA)", fill=C_PRIMARY, font=f_title)

    # Bouton de soumission FormState
    draw.rounded_rectangle([20, 660, w-20, 710], radius=10, fill=C_PRIMARY)
    draw.text((w//2, 685), "CONFIRMER ET ÉMETTRE LE BILLET", fill="white", font=f_bold, anchor="mm")

    img.save(os.path.join(OUTPUT_DIR, "ui_booking_form.png"))
    print("[OK] ui_booking_form.png généré")

# -----------------------------------------------------------------------------
# 3. SCREEN: BILLET NUMÉRIQUE QR CODE SÉCURISÉ
# -----------------------------------------------------------------------------
def make_qr_ticket():
    img, draw = create_phone_frame("Mon Billet Numérique")
    w, h = img.size
    f_title, f_sub, f_body, f_bold, f_small, f_badge = get_fonts()

    # Carte Billet (Style Carte d'embarquement / Boarding pass)
    card_top = 95
    card_h = 560
    draw.rounded_rectangle([20, card_top, w-20, card_top+card_h], radius=14, fill=C_SURFACE, outline=C_PRIMARY, width=2)

    # En-tête Billet
    draw.rounded_rectangle([20, card_top, w-20, card_top+65], radius=14, fill=C_PRIMARY)
    draw.rectangle([20, card_top+45, w-20, card_top+65], fill=C_PRIMARY) # Raccord coin
    draw.text((w//2, card_top+22), "BILLET OFFICIEL DE VISITE", fill="white", font=f_sub, anchor="mm")
    draw.text((w//2, card_top+45), "CASAMANCE TOURISME & CULTURE", fill=(200, 235, 220), font=f_badge, anchor="mm")

    # Données Circuit
    draw.text((35, card_top+80), "Circuit :", fill=C_MUTED, font=f_small)
    draw.text((35, card_top+98), "Île de Carabane (Visite Guidée)", fill=C_TEXT, font=f_bold)

    draw.text((35, card_top+125), "Réf. Réservation :", fill=C_MUTED, font=f_small)
    draw.text((35, card_top+143), "CAS-RES-2026-042", fill=C_PRIMARY, font=f_title)

    draw.text((w-150, card_top+125), "Statut :", fill=C_MUTED, font=f_small)
    draw.rounded_rectangle([w-150, card_top+142, w-35, card_top+165], radius=5, fill=(220, 252, 231))
    draw.text((w-92, card_top+153), "CONFIRMÉE", fill=C_SUCCESS, font=f_badge, anchor="mm")

    # Ligne pointillée de séparation
    for dx in range(30, w-30, 8):
        draw.line([dx, card_top+180, dx+4, card_top+180], fill=C_BORDER, width=2)

    # Détails Effectif et Date
    draw.text((35, card_top+195), "Date : Samedi 12 Déc. 2026", fill=C_TEXT, font=f_body)
    draw.text((35, card_top+215), "Visiteurs : 2 Personnes", fill=C_TEXT, font=f_body)
    draw.text((w-140, card_top+195), "Règlement : Wave", fill=C_TEXT, font=f_body)
    draw.text((w-140, card_top+215), "Total : 10 000 FCFA", fill=C_PRIMARY, font=f_bold)

    # Zone QR Code
    qr_box_y = card_top + 245
    qr_size = 190
    draw.rounded_rectangle([w//2-qr_size//2, qr_box_y, w//2+qr_size//2, qr_box_y+qr_size], radius=10, fill=(248, 250, 252), outline=C_BORDER)

    # Génération d'un motif QR Code réaliste avec les 3 mires d'alignement
    qr_x = w//2 - qr_size//2 + 15
    qr_y = qr_box_y + 15
    grid_size = 25
    cell = (qr_size - 30) // grid_size

    # Matrice pseudo-aléatoire reproductible
    np.random.seed(42)
    matrix = np.random.choice([0, 1], size=(grid_size, grid_size), p=[0.55, 0.45])

    # Forcer les 3 mires de repère aux coins
    def add_finder_pattern(r0, c0):
        matrix[r0:r0+7, c0:c0+7] = 1
        matrix[r0+1:r0+6, c0+1:c0+6] = 0
        matrix[r0+2:r0+5, c0+2:c0+5] = 1

    add_finder_pattern(0, 0)
    add_finder_pattern(0, grid_size-7)
    add_finder_pattern(grid_size-7, 0)

    for r in range(grid_size):
        for c in range(grid_size):
            if matrix[r, c] == 1:
                draw.rectangle([qr_x + c*cell, qr_y + r*cell, qr_x + (c+1)*cell, qr_y + (r+1)*cell], fill=C_DARK)

    # Texte de consignes sous le QR Code
    draw.text((w//2, card_top+455), "Présentez ce QR Code au guide officiel", fill=C_TEXT, font=f_bold, anchor="mm")
    draw.text((w//2, card_top+475), "Billet vérifiable hors-ligne • Sécurisé anti-rejeu", fill=C_MUTED, font=f_small, anchor="mm")

    # Boutons d'action
    draw.rounded_rectangle([35, card_top+505, w//2-8, card_top+545], radius=6, fill=C_PRIMARY_LIGHT, outline=C_PRIMARY)
    draw.text((w//4+10, card_top+525), "📥 Télécharger", fill=C_PRIMARY, font=f_bold, anchor="mm")

    draw.rounded_rectangle([w//2+8, card_top+505, w-35, card_top+545], radius=6, fill=C_PRIMARY_LIGHT, outline=C_PRIMARY)
    draw.text((3*w//4-10, card_top+525), "📤 Partager", fill=C_PRIMARY, font=f_bold, anchor="mm")

    img.save(os.path.join(OUTPUT_DIR, "ui_qr_ticket.png"))
    print("[OK] ui_qr_ticket.png généré")

# -----------------------------------------------------------------------------
# 4. SCREEN: ESPACE GUIDE OFFICIEL & VALIDATION ANTI-REJEU
# -----------------------------------------------------------------------------
def make_guide_dashboard():
    img, draw = create_phone_frame("Espace Guide — Carabane")
    w, h = img.size
    f_title, f_sub, f_body, f_bold, f_small, f_badge = get_fonts()

    # En-tête Guide Officiel
    draw.rounded_rectangle([20, 95, w-20, 160], radius=8, fill=C_PRIMARY)
    draw.text((35, 108), "Poste de Contrôle & Validation Guide", fill="white", font=f_sub)
    draw.text((35, 130), "Session sécurisée par PIN '2026' • Guide : Lamine", fill=(210, 240, 225), font=f_small)

    # Compteurs journaliers (Statistiques & Audit Caisse)
    draw.rounded_rectangle([20, 175, w//2-8, 255], radius=8, fill=C_SURFACE, outline=C_BORDER)
    draw.text((w//4+6, 192), "Entrées Validées", fill=C_MUTED, font=f_small, anchor="mm")
    draw.text((w//4+6, 222), "18", fill=C_PRIMARY, font=f_title, anchor="mm")

    draw.rounded_rectangle([w//2+8, 175, w-20, 255], radius=8, fill=C_SURFACE, outline=C_BORDER)
    draw.text((3*w//4-6, 192), "Caisse Guichet", fill=C_MUTED, font=f_small, anchor="mm")
    draw.text((3*w//4-6, 222), "90 000 F", fill=C_ACCENT, font=f_title, anchor="mm")

    # Zone de scan / saisie
    draw.text((20, 275), "Contrôle d'accès visiteur :", fill=C_TEXT, font=f_sub)
    draw.rounded_rectangle([20, 298, w-20, 345], radius=8, fill=C_SURFACE, outline=C_PRIMARY, width=2)
    draw.text((35, 314), "Code : CAS-RES-2026-042", fill=C_TEXT, font=f_bold)
    draw.rounded_rectangle([w-105, 305, w-28, 338], radius=6, fill=C_PRIMARY)
    draw.text((w-66, 321), "VALIDER", fill="white", font=f_badge, anchor="mm")

    # Résultat de validation Atomique / Anti-rejeu
    draw.rounded_rectangle([20, 360, w-20, 480], radius=10, fill=(240, 253, 244), outline=C_SUCCESS, width=2)
    draw.text((w//2, 385), "✓ BILLET VALIDÉ AVEC SUCCÈS", fill=C_SUCCESS, font=f_sub, anchor="mm")
    draw.text((w//2, 410), "Horodatage : 12/12/2026 à 10:14:22", fill=C_MUTED, font=f_small, anchor="mm")
    draw.text((w//2, 432), "Titulaire : Moussa DIOP (2 personnes)", fill=C_TEXT, font=f_bold, anchor="mm")
    draw.text((w//2, 455), "Statut basculé : CONFIRMEE ➔ UTILISEE", fill=C_PRIMARY, font=f_small, anchor="mm")

    # Journal des derniers scans
    draw.text((20, 500), "Dernières validations sur site :", fill=C_TEXT, font=f_sub)

    scans = [
        ("CAS-RES-2026-042", "2 pers.", "10:14", "UTILISEE", C_SUCCESS),
        ("CAS-RES-2026-039", "1 pers.", "09:55", "UTILISEE", C_SUCCESS),
        ("CAS-RES-2026-037", "4 pers.", "09:30", "UTILISEE", C_SUCCESS),
    ]

    for i, (ref, pers, heure, st, col) in enumerate(scans):
        sy = 530 + i*48
        draw.rounded_rectangle([20, sy, w-20, sy+40], radius=6, fill=C_SURFACE, outline=C_BORDER)
        draw.text((32, sy+12), f"Billet {ref} ({pers})", fill=C_TEXT, font=f_body)
        draw.text((w-115, sy+12), heure, fill=C_MUTED, font=f_small)
        draw.rounded_rectangle([w-75, sy+9, w-28, sy+31], radius=4, fill=(220, 252, 231))
        draw.text((w-51, sy+20), st, fill=col, font=f_badge, anchor="mm")

    # Bouton Scanner Caméra
    draw.rounded_rectangle([20, 680, w-20, 725], radius=10, fill=C_PRIMARY)
    draw.text((w//2, 702), "📷 OUVRIR LE SCANNER QR CAMERA", fill="white", font=f_bold, anchor="mm")

    img.save(os.path.join(OUTPUT_DIR, "ui_guide_dashboard.png"))
    print("[OK] ui_guide_dashboard.png généré")

if __name__ == "__main__":
    make_site_details()
    make_booking_form()
    make_qr_ticket()
    make_guide_dashboard()
    print("[ALL DONE] Tous les mockups d'écrans UI ont été générés avec succès !")
