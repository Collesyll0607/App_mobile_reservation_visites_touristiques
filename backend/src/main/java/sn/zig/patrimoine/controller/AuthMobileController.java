package sn.zig.patrimoine.controller;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.web.bind.annotation.*;
import sn.zig.patrimoine.model.CompteMobile;
import sn.zig.patrimoine.model.UtilisateurBdd;
import sn.zig.patrimoine.repository.CompteMobileRepository;
import sn.zig.patrimoine.repository.UtilisateurBddRepository;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Contrôleur REST d'authentification pour l'application mobile Flutter (Pôle 1 : Collé SYLL)
 * Synchronisé avec la table principale 'utilisateurs' (BCrypt) et 'comptes_mobile' (BCrypt).
 */
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
@CrossOrigin(origins = "*")
public class AuthMobileController {

    private final UtilisateurBddRepository utilisateurBddRepository;
    private final CompteMobileRepository compteRepository;
    private final BCryptPasswordEncoder passwordEncoder = new BCryptPasswordEncoder();

    private boolean isBcryptHash(String value) {
        return value != null && (value.startsWith("$2a$") || value.startsWith("$2b$") || value.startsWith("$2y$"));
    }

    private boolean verifyPassword(String rawPassword, String storedPassword) {
        if (rawPassword == null || storedPassword == null) {
            return false;
        }
        if (isBcryptHash(storedPassword)) {
            return passwordEncoder.matches(rawPassword, storedPassword);
        }
        return storedPassword.equals(rawPassword);
    }

    private Map<String, Object> toSafeUserMap(UtilisateurBdd u) {
        Map<String, Object> map = new HashMap<>();
        map.put("id", u.getId());
        map.put("username", u.getUsername());
        map.put("nomComplet", ((u.getPrenom() != null ? u.getPrenom() + " " : "")
                + (u.getNom() != null ? u.getNom() : "")).trim());
        map.put("email", u.getEmail());
        map.put("telephone", u.getTelephone() != null ? u.getTelephone() : "");
        map.put("role", u.getRole() != null ? u.getRole() : "TOURISTE");
        map.put("languesParlees", u.getLangues() != null ? u.getLangues() : "Français");
        return map;
    }

    private Map<String, Object> toSafeCompteMap(CompteMobile c) {
        Map<String, Object> map = new HashMap<>();
        map.put("id", c.getId());
        map.put("nomComplet", c.getNomComplet());
        map.put("email", c.getEmail());
        map.put("telephone", c.getTelephone() != null ? c.getTelephone() : "");
        map.put("role", c.getRole() != null ? c.getRole() : "TOURISTE");
        map.put("languesParlees", c.getLanguesParlees() != null ? c.getLanguesParlees() : "Français");
        map.put("tarifGuideJournalier", c.getTarifGuideJournalier());
        return map;
    }

    @GetMapping("/users")
    public List<Map<String, Object>> getAllUsers() {
        return utilisateurBddRepository.findAll().stream()
                .map(this::toSafeUserMap)
                .toList();
    }

    @PostMapping("/login")
    public ResponseEntity<?> login(@RequestBody Map<String, String> payload) {
        String identifiant = payload.getOrDefault("email", "").trim();
        String password = payload.getOrDefault("motDePasse", "").trim();

        // 1. Recherche dans la table principale 'utilisateurs' (par email OU par username)
        Optional<UtilisateurBdd> optUser = utilisateurBddRepository.findByEmailIgnoreCase(identifiant);
        if (optUser.isEmpty()) {
            optUser = utilisateurBddRepository.findByUsernameIgnoreCase(identifiant);
        }

        if (optUser.isPresent()) {
            UtilisateurBdd u = optUser.get();
            if (verifyPassword(password, u.getPassword())) {
                if (!isBcryptHash(u.getPassword())) {
                    u.setPassword(passwordEncoder.encode(password));
                    utilisateurBddRepository.save(u);
                }
                Map<String, Object> response = toSafeUserMap(u);
                response.put("role", "TOURISTE");
                return ResponseEntity.ok(response);
            }
        }

        // 2. Recherche complémentaire dans 'comptes_mobile' (avec migration transparente vers BCrypt)
        Optional<CompteMobile> optMobile = compteRepository.findByEmailIgnoreCase(identifiant);
        if (optMobile.isPresent() && verifyPassword(password, optMobile.get().getMotDePasse())) {
            CompteMobile c = optMobile.get();
            if (!isBcryptHash(c.getMotDePasse())) {
                c.setMotDePasse(passwordEncoder.encode(password));
                compteRepository.save(c);
            }
            return ResponseEntity.ok(toSafeCompteMap(c));
        }

        return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(Map.of("message", "Email/identifiant ou mot de passe incorrect."));
    }

    @PostMapping("/register")
    public ResponseEntity<?> register(@RequestBody CompteMobile nouveau) {
        String email = nouveau.getEmail() != null ? nouveau.getEmail().trim() : "";
        if (email.isBlank()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("message", "L'email est obligatoire."));
        }
        if (nouveau.getMotDePasse() == null || nouveau.getMotDePasse().isBlank()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("message", "Le mot de passe est obligatoire."));
        }
        if (utilisateurBddRepository.findByEmailIgnoreCase(email).isPresent()
                || compteRepository.findByEmailIgnoreCase(email).isPresent()) {
            return ResponseEntity.status(HttpStatus.CONFLICT)
                    .body(Map.of("message", "Un compte existe déjà avec cet email dans MySQL."));
        }

        String nomComplet = nouveau.getNomComplet() != null ? nouveau.getNomComplet().trim() : "Touriste";
        String prenom = nomComplet;
        String nom = "Visiteur";
        if (nomComplet.contains(" ")) {
            int idx = nomComplet.lastIndexOf(" ");
            prenom = nomComplet.substring(0, idx).trim();
            nom = nomComplet.substring(idx + 1).trim();
        }
        String baseUsername = email.split("@")[0] + "_" + (System.currentTimeMillis() % 1000);
        String hashedPassword = passwordEncoder.encode(nouveau.getMotDePasse());

        UtilisateurBdd u = UtilisateurBdd.builder()
                .username(baseUsername)
                .password(hashedPassword)
                .prenom(prenom)
                .nom(nom)
                .email(email)
                .telephone(nouveau.getTelephone())
                .role("ROLE_TOURISTE")
                .actif(true)
                .guideValide(true)
                .langues(nouveau.getLanguesParlees())
                .dateInscription(LocalDateTime.now())
                .build();
        UtilisateurBdd savedBdd = utilisateurBddRepository.save(u);

        nouveau.setEmail(email);
        nouveau.setMotDePasse(hashedPassword);
        nouveau.setRole("TOURISTE");
        compteRepository.save(nouveau);

        Map<String, Object> response = toSafeUserMap(savedBdd);
        response.put("nomComplet", nomComplet);
        response.put("role", "TOURISTE");
        return ResponseEntity.status(HttpStatus.CREATED).body(response);
    }

    @PostMapping("/reset-password")
    public ResponseEntity<?> resetPassword(@RequestBody Map<String, String> payload) {
        String identifiant = payload.getOrDefault("email", "").trim();
        String newPass = payload.getOrDefault("nouveauMotDePasse", "").trim();

        if (identifiant.isBlank() || newPass.isBlank()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("message", "L'email et le nouveau mot de passe sont obligatoires."));
        }

        String hashedPassword = passwordEncoder.encode(newPass);
        boolean found = false;

        Optional<UtilisateurBdd> optUser = utilisateurBddRepository.findByEmailIgnoreCase(identifiant);
        if (optUser.isEmpty()) {
            optUser = utilisateurBddRepository.findByUsernameIgnoreCase(identifiant);
        }
        if (optUser.isPresent()) {
            UtilisateurBdd u = optUser.get();
            u.setPassword(hashedPassword);
            utilisateurBddRepository.save(u);
            found = true;
        }

        Optional<CompteMobile> optMobile = compteRepository.findByEmailIgnoreCase(identifiant);
        if (optMobile.isPresent()) {
            CompteMobile c = optMobile.get();
            c.setMotDePasse(hashedPassword);
            compteRepository.save(c);
            found = true;
        }

        if (!found) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body(Map.of("message", "Aucun compte trouvé avec cet email dans la base MySQL."));
        }
        return ResponseEntity.ok(Map.of("message", "Mot de passe mis à jour dans MySQL."));
    }

    @PutMapping("/profile/{id}")
    public ResponseEntity<?> updateProfile(@PathVariable("id") Long id,
                                           @RequestBody Map<String, String> payload) {
        Optional<UtilisateurBdd> opt = utilisateurBddRepository.findById(id);
        if (opt.isPresent()) {
            UtilisateurBdd u = opt.get();
            if (payload.containsKey("nomComplet")) {
                String nc = payload.get("nomComplet").trim();
                if (nc.contains(" ")) {
                    int idx = nc.lastIndexOf(" ");
                    u.setPrenom(nc.substring(0, idx).trim());
                    u.setNom(nc.substring(idx + 1).trim());
                } else {
                    u.setPrenom(nc);
                }
            }
            if (payload.containsKey("telephone")) {
                u.setTelephone(payload.get("telephone"));
            }
            if (payload.containsKey("languesParlees")) {
                u.setLangues(payload.get("languesParlees"));
            }
            utilisateurBddRepository.save(u);
        }
        return ResponseEntity.ok(Map.of("status", "updated"));
    }
}
