package sn.zig.patrimoine.exception;

public class ReservationAlreadyUsedException extends RuntimeException {
    public ReservationAlreadyUsedException(String message) {
        super(message);
    }
}
