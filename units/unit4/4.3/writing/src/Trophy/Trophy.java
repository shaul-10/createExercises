public class Trophy {
    public static final int MIN_YEAR = 1900;
    public static final int MAX_YEAR = 2100;
    public static final int DEF_YEAR = 2000;
    public static final int MIN_PLACE = 1;
    public static final int MAX_PLACE = 3;
    public static final int DEF_PLACE = 3;

    private String _sport;
    private int _year;
    private int _place;

    public Trophy(String sport, int year, int place) {
        _sport = sport;
        if (year >= MIN_YEAR && year <= MAX_YEAR) {
            _year = year;
        } else {
            _year = DEF_YEAR;
        }
        if (place >= MIN_PLACE && place <= MAX_PLACE) {
            _place = place;
        } else {
            _place = DEF_PLACE;
        }
    }

    public String getSport() {
        return _sport;
    }

    public int getYear() {
        return _year;
    }

    public int getPlace() {
        return _place;
    }

    public String toString() {
        return _sport + " " + _year + ", place " + _place;
    }

    public boolean equals(Trophy other) {
        if (_sport.equals(other._sport) && _year == other._year && _place == other._place) {
            return true;
        } else {
            return false;
        }
    }

    public boolean samePlace(Trophy other) {
        if (_place == other._place) {
            return true;
        } else {
            return false;
        }
    }
}
