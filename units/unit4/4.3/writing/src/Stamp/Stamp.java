public class Stamp {
    public static final int MIN_VALUE = 1;
    public static final int MAX_VALUE = 100;
    public static final int DEF_VALUE = 1;

    private String _country;
    private int _value;

    public Stamp(String country, int value) {
        _country = country;
        if (validValue(value)) {
            _value = value;
        } else {
            _value = DEF_VALUE;
        }
    }

    public String getCountry() {
        return _country;
    }

    public int getValue() {
        return _value;
    }

    public boolean equals(Stamp other) {
        if (_country.equals(other._country) && _value == other._value) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validValue(int value) {
        if (value >= MIN_VALUE && value <= MAX_VALUE) {
            return true;
        } else {
            return false;
        }
    }
}
