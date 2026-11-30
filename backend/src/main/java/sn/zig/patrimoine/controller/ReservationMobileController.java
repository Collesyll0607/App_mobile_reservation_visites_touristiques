package sn.zig.patrimoine.controller;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import sn.zig.patrimoine.exception.BadRequestException;
import sn.zig.patrimoine.exception.ReservationAlreadyUsedException;
import sn.zig.patrimoine.exception.ResourceNotFoundException;
import sn.zig.patrimoine.model.ReservationMobile;
import sn.zig.patrimoine.repository.ReservationMobileRepository;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * Contrôleur REST des Réservations de Visites Touristiques (Flutter -> MySQL)
 * Expose /api/reservations pour sauvegarder, consulter, modifier le statut (avec contrôle anti-rejeu) et supprimer.
 */
@RestController
@RequestMapping("/api/reservations")
@RequiredArgsConstructor
@CrossOrigin(origins = "*")
public class ReservationMobileController {

    private static final Set<String> STATUTS_VALIDES =
            Set.of("EN_ATTENTE", "CONFIRMEE", "ANNULEE", "EFFECTUEE");

    private final ReservationMobileRepository reservationRepository;

    @GetMapping
    public List<ReservationMobile> getAllReservations() {
        return reservationRepository.findAllByOrderByIdDesc();
    }

    @GetMapping("/code/{code}")
    public ResponseEntity<ReservationMobile> getByCode(@PathVariable("code") String code) {
        ReservationMobile res = reservationRepository.findByCodeReservation(code)
                .orElseThrow(() -> new ResourceNotFoundException("Réservation introuvable : " + code));
        return ResponseEntity.ok(res);
    }

    @PostMapping
    public ResponseEntity<ReservationMobile> saveReservation(@RequestBody ReservationMobile req) {
        if (req.getCodeReservation() == null || req.getCodeReservation().isBlank()) {
            throw new BadRequestException("Le code de réservation est obligatoire.");
        }

        Optional<ReservationMobile> existingOpt =
                reservationRepository.findByCodeReservation(req.getCodeReservation());

        if (existingOpt.isPresent()) {
            ReservationMobile existing = existingOpt.get();
            if ("EFFECTUEE".equalsIgnoreCase(existing.getStatut())) {
                throw new ReservationAlreadyUsedException(
                        "Impossible de modifier un billet déjà validé (contrôle anti-rejeu) : "
                                + req.getCodeReservation());
            }
            existing.setPatrimoineId(req.getPatrimoineId());
            existing.setNomPatrimoine(req.getNomPatrimoine());
            existing.setNomTouriste(req.getNomTouriste());
            existing.setDateVisite(req.getDateVisite());
            existing.setCreneauHoraire(req.getCreneauHoraire());
            existing.setNombrePersonnes(req.getNombrePersonnes());
            existing.setNomGuide(req.getNomGuide());
            existing.setMontantTotal(req.getMontantTotal());
            existing.setModePaiement(req.getModePaiement());
            existing.setStatut(req.getStatut());
            return ResponseEntity.ok(reservationRepository.save(existing));
        }

        req.setId(null);
        ReservationMobile saved = reservationRepository.save(req);
        return ResponseEntity.status(HttpStatus.CREATED).body(saved);
    }

    @PutMapping("/{code}/statut")
    public ResponseEntity<ReservationMobile> updateStatut(
            @PathVariable("code") String code,
            @RequestBody Map<String, String> payload) {
        ReservationMobile res = reservationRepository.findByCodeReservation(code)
                .orElseThrow(() -> new ResourceNotFoundException("Billet introuvable : " + code));

        String nouveauStatut = payload.getOrDefault("statut", "").trim().toUpperCase();
        if (nouveauStatut.isEmpty() || !STATUTS_VALIDES.contains(nouveauStatut)) {
            throw new BadRequestException("Statut de réservation invalide : " + nouveauStatut);
        }

        // Contrôle anti-rejeu côté serveur : un billet déjà EFFECTUEE ne peut plus être revalidé
        if ("EFFECTUEE".equalsIgnoreCase(res.getStatut()) && "EFFECTUEE".equals(nouveauStatut)) {
            throw new ReservationAlreadyUsedException(
                    "Ce billet a déjà été validé (contrôle anti-rejeu) : " + code);
        }

        // Une réservation annulée ne peut pas être validée comme effectuée
        if ("ANNULEE".equalsIgnoreCase(res.getStatut()) && "EFFECTUEE".equals(nouveauStatut)) {
            throw new BadRequestException("Impossible de valider une réservation annulée : " + code);
        }

        res.setStatut(nouveauStatut);
        if (payload.containsKey("modePaiement") && !payload.get("modePaiement").isBlank()) {
            res.setModePaiement(payload.get("modePaiement"));
        }
        if (payload.containsKey("nomGuide") && !payload.get("nomGuide").isBlank()) {
            res.setNomGuide(payload.get("nomGuide"));
        }
        return ResponseEntity.ok(reservationRepository.save(res));
    }

    @DeleteMapping("/{code}")
    public ResponseEntity<Void> deleteByCode(@PathVariable("code") String code) {
        ReservationMobile res = reservationRepository.findByCodeReservation(code)
                .orElseThrow(() -> new ResourceNotFoundException("Réservation introuvable : " + code));
        reservationRepository.delete(res);
        return ResponseEntity.noContent().build();
    }
}
