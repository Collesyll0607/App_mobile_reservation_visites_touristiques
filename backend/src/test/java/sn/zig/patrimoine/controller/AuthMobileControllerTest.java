package sn.zig.patrimoine.controller;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.MediaType;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import sn.zig.patrimoine.model.CompteMobile;
import sn.zig.patrimoine.model.UtilisateurBdd;
import sn.zig.patrimoine.repository.CompteMobileRepository;
import sn.zig.patrimoine.repository.UtilisateurBddRepository;

import java.util.List;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@ExtendWith(MockitoExtension.class)
class AuthMobileControllerTest {

    @Mock
    private UtilisateurBddRepository utilisateurBddRepository;

    @Mock
    private CompteMobileRepository compteRepository;

    @InjectMocks
    private AuthMobileController controller;

    private MockMvc mockMvc;
    private final BCryptPasswordEncoder encoder = new BCryptPasswordEncoder();

    @BeforeEach
    void setUp() {
        mockMvc = MockMvcBuilders.standaloneSetup(controller).build();
    }

    @Test
    void register_hashesPasswordWithBcryptInBothTables_returns201() throws Exception {
        when(utilisateurBddRepository.findByEmailIgnoreCase("fatou@uasz.sn")).thenReturn(Optional.empty());
        when(compteRepository.findByEmailIgnoreCase("fatou@uasz.sn")).thenReturn(Optional.empty());
        when(utilisateurBddRepository.save(any(UtilisateurBdd.class))).thenAnswer(inv -> {
            UtilisateurBdd u = inv.getArgument(0);
            u.setId(10L);
            return u;
        });
        when(compteRepository.save(any(CompteMobile.class))).thenAnswer(inv -> inv.getArgument(0));

        String body = """
                {
                  "nomComplet": "Fatou Diallo",
                  "email": "fatou@uasz.sn",
                  "motDePasse": "Secret2026!",
                  "telephone": "+221770001122"
                }
                """;

        mockMvc.perform(post("/api/auth/register")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(body))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.email").value("fatou@uasz.sn"))
                .andExpect(jsonPath("$.password").doesNotExist())
                .andExpect(jsonPath("$.motDePasse").doesNotExist());

        ArgumentCaptor<CompteMobile> compteCaptor = ArgumentCaptor.forClass(CompteMobile.class);
        verify(compteRepository).save(compteCaptor.capture());
        assertTrue(compteCaptor.getValue().getMotDePasse().startsWith("$2a$"));
        assertTrue(encoder.matches("Secret2026!", compteCaptor.getValue().getMotDePasse()));
    }

    @Test
    void login_validBcryptPassword_returns200WithoutPassword() throws Exception {
        UtilisateurBdd user = UtilisateurBdd.builder()
                .id(1L)
                .username("touriste")
                .prenom("Aïssatou")
                .nom("Fall")
                .email("aissatou.fall@gmail.com")
                .password(encoder.encode("passer123"))
                .role("ROLE_TOURISTE")
                .build();

        when(utilisateurBddRepository.findByEmailIgnoreCase("aissatou.fall@gmail.com"))
                .thenReturn(Optional.of(user));

        mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"email\":\"aissatou.fall@gmail.com\",\"motDePasse\":\"passer123\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.email").value("aissatou.fall@gmail.com"))
                .andExpect(jsonPath("$.password").doesNotExist());
    }

    @Test
    void login_wrongPassword_returns401() throws Exception {
        UtilisateurBdd user = UtilisateurBdd.builder()
                .id(1L)
                .email("aissatou.fall@gmail.com")
                .password(encoder.encode("passer123"))
                .build();

        when(utilisateurBddRepository.findByEmailIgnoreCase("aissatou.fall@gmail.com"))
                .thenReturn(Optional.of(user));
        when(compteRepository.findByEmailIgnoreCase("aissatou.fall@gmail.com"))
                .thenReturn(Optional.empty());

        mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"email\":\"aissatou.fall@gmail.com\",\"motDePasse\":\"mauvais\"}"))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void getAllUsers_neverExposesPasswords() throws Exception {
        UtilisateurBdd user = UtilisateurBdd.builder()
                .id(1L)
                .username("touriste")
                .prenom("Aïssatou")
                .nom("Fall")
                .email("aissatou.fall@gmail.com")
                .password(encoder.encode("passer123"))
                .role("ROLE_TOURISTE")
                .build();

        when(utilisateurBddRepository.findAll()).thenReturn(List.of(user));

        mockMvc.perform(get("/api/auth/users"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].email").value("aissatou.fall@gmail.com"))
                .andExpect(jsonPath("$[0].password").doesNotExist());
    }
}
