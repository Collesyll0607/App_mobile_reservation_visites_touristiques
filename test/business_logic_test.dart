import 'package:flutter_test/flutter_test.dart';
import 'package:reservation_visites_touristiques/core/models/reservation.dart';
import 'package:reservation_visites_touristiques/features_colle/map/location_service.dart';

void main() {
  group('LocationService.calculerDistanceKm (Formule de Haversine)', () {
    test('distance identique vaut 0 km', () {
      final d = LocationService.calculerDistanceKm(
        lat1: 12.5833,
        lon1: -16.2719,
        lat2: 12.5833,
        lon2: -16.2719,
      );
      expect(d, equals(0.0));
    });

    test('distance Ziguinchor -> Île de Carabane est cohérente (~46.7 km)', () {
      final d = LocationService.calculerDistanceKm(
        lat1: 12.5833,
        lon1: -16.2719,
        lat2: 12.5567,
        lon2: -16.7025,
      );
      expect(d, greaterThan(45.0));
      expect(d, lessThan(48.5));
    });

    test('distance Ziguinchor -> Cap Skirring est cohérente (~56 km)', () {
      final d = LocationService.calculerDistanceKm(
        lat1: 12.5833,
        lon1: -16.2719,
        lat2: 12.3936,
        lon2: -16.7436,
      );
      expect(d, greaterThan(53.0));
      expect(d, lessThan(58.0));
    });
  });

  group('Reservation sérialisation JSON et transition de statut', () {
    test('toJson puis fromJson conserve intégralement les champs', () {
      final original = Reservation(
        id: 42,
        patrimoineId: 4,
        nomPatrimoine: 'Île Historique de Carabane',
        nomTouriste: 'Moussa Diop',
        dateVisite: '2026-12-12',
        creneauHoraire: '09h00 - 12h00',
        nombrePersonnes: 2,
        nomGuide: 'Mamadou Lamine Diedhiou',
        montantTotal: 16000.0,
        modePaiement: 'WAVE',
        statut: 'CONFIRMEE',
        codeReservation: 'ZIG-42001',
      );

      final restored = Reservation.fromJson(original.toJson());
      expect(restored.codeReservation, equals('ZIG-42001'));
      expect(restored.statut, equals('CONFIRMEE'));
      expect(restored.modePaiement, equals('WAVE'));
      expect(restored.montantTotal, equals(16000.0));
      expect(restored.nombrePersonnes, equals(2));
    });

    test('copyWith met à jour le statut sans altérer les autres attributs', () {
      const res = Reservation(
        id: 99,
        patrimoineId: 4,
        nomPatrimoine: 'Île Historique de Carabane',
        nomTouriste: 'Moussa Diop',
        dateVisite: '2026-12-12',
        creneauHoraire: '09h00 - 12h00',
        nombrePersonnes: 2,
        montantTotal: 6000.0,
        modePaiement: 'SUR_PLACE',
        statut: 'EN_ATTENTE',
        codeReservation: 'ZIG-55123',
      );

      final validated = res.copyWith(statut: 'EFFECTUEE');
      expect(validated.statut, equals('EFFECTUEE'));
      expect(validated.codeReservation, equals('ZIG-55123'));
      expect(validated.montantTotal, equals(6000.0));
    });
  });
}
