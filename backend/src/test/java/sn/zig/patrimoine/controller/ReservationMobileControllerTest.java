package sn.zig.patrimoine.controller;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import sn.zig.patrimoine.exception.GlobalExceptionHandler;
import sn.zig.patrimoine.model.ReservationMobile;
import sn.zig.patrimoine.repository.ReservationMobileRepository;

import java.util.Optional;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@ExtendWith(MockitoExtension.class)
class ReservationMobileControllerTest {

    @Mock
    private ReservationMobileRepository reservationRepository;

    @InjectMocks
    private ReservationMobileController controller;

    private MockMvc mockMvc;

    @BeforeEach
    void setUp() {
        mockMvc = MockMvcBuilders.standaloneSetup(controller)
                .setControllerAdvice(new GlobalExceptionHandler())
                .build();
    }

    @Test
    void saveReservation_createsNewReservation_returns201() throws Exception {
        ReservationMobile saved = ReservationMobile.builder()
                .id(1L)
                .patrimoineId(4L)
                .nomPatrimoine("Île Historique de Carabane")
                .nomTouriste("Moussa Diop")
                .dateVisite("2026-12-12")
                .creneauHoraire("09h00 - 12h00")
                .nombrePersonnes(2)
                .montantTotal(6000.0)
                .modePaiement("WAVE")
                .statut("CONFIRMEE")
                .codeReservation("ZIG-42001")
                .build();

        when(reservationRepository.findByCodeReservation("ZIG-42001")).thenReturn(Optional.empty());
        when(reservationRepository.save(any(ReservationMobile.class))).thenReturn(saved);

        String body = """
                {
                  "patrimoineId": 4,
                  "nomPatrimoine": "Île Historique de Carabane",
                  "nomTouriste": "Moussa Diop",
                  "dateVisite": "2026-12-12",
                  "creneauHoraire": "09h00 - 12h00",
                  "nombrePersonnes": 2,
                  "montantTotal": 6000.0,
                  "modePaiement": "WAVE",
                  "statut": "CONFIRMEE",
                  "codeReservation": "ZIG-42001"
                }
                """;

        mockMvc.perform(post("/api/reservations")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(body))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.codeReservation").value("ZIG-42001"))
                .andExpect(jsonPath("$.statut").value("CONFIRMEE"));
    }

    @Test
    void updateStatut_confirmeeToEffectuee_returns200() throws Exception {
        ReservationMobile existing = ReservationMobile.builder()
                .id(1L)
                .codeReservation("ZIG-42001")
                .statut("CONFIRMEE")
                .modePaiement("WAVE")
                .build();

        when(reservationRepository.findByCodeReservation("ZIG-42001")).thenReturn(Optional.of(existing));
        when(reservationRepository.save(any(ReservationMobile.class))).thenAnswer(inv -> inv.getArgument(0));

        mockMvc.perform(put("/api/reservations/ZIG-42001/statut")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"statut\": \"EFFECTUEE\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.statut").value("EFFECTUEE"));
    }

    @Test
    void updateStatut_alreadyEffectuee_triggersAntiReplay409() throws Exception {
        ReservationMobile alreadyUsed = ReservationMobile.builder()
                .id(1L)
                .codeReservation("ZIG-42001")
                .statut("EFFECTUEE")
                .modePaiement("WAVE")
                .build();

        when(reservationRepository.findByCodeReservation("ZIG-42001")).thenReturn(Optional.of(alreadyUsed));

        mockMvc.perform(put("/api/reservations/ZIG-42001/statut")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"statut\": \"EFFECTUEE\"}"))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.error").value("RESERVATION_ALREADY_USED"));
    }

    @Test
    void updateStatut_annuleeToEffectuee_returns400() throws Exception {
        ReservationMobile cancelled = ReservationMobile.builder()
                .id(2L)
                .codeReservation("ZIG-99999")
                .statut("ANNULEE")
                .build();

        when(reservationRepository.findByCodeReservation("ZIG-99999")).thenReturn(Optional.of(cancelled));

        mockMvc.perform(put("/api/reservations/ZIG-99999/statut")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"statut\": \"EFFECTUEE\"}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.error").value("BAD_REQUEST"));
    }

    @Test
    void getByCode_unknownCode_returns404() throws Exception {
        when(reservationRepository.findByCodeReservation("ZIG-00000")).thenReturn(Optional.empty());

        mockMvc.perform(get("/api/reservations/code/ZIG-00000"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.error").value("NOT_FOUND"));
    }

    @Test
    void updateStatut_invalidStatus_returns400() throws Exception {
        ReservationMobile existing = ReservationMobile.builder()
                .id(1L)
                .codeReservation("ZIG-42001")
                .statut("CONFIRMEE")
                .build();

        when(reservationRepository.findByCodeReservation("ZIG-42001")).thenReturn(Optional.of(existing));

        mockMvc.perform(put("/api/reservations/ZIG-42001/statut")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"statut\": \"INVALIDE\"}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.error").value("BAD_REQUEST"));
    }
}
