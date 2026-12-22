public class Odometer {
    public static final int MIN_KM = 0;
    public static final int DEF_KM = 0;

    private int _km;

    public Odometer(int km) {
        if (km >= MIN_KM) {
            _km = km;
        } else {
            _km = DEF_KM;
        }
    }

    public int getKm() {
        return _km;
    }

    public void drive(int km) {
        if (km > 0) {
            _km = _km + km;
        }
    }

    public int kmSince(Odometer other) {
        return Math.abs(_km - other.getKm());
    }

    public String toString() {
        return _km + " km";
    }
}
