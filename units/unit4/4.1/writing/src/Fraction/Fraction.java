public class Fraction {
    private int _numerator;
    private int _denominator;

    public Fraction(int numerator, int denominator) {
        _numerator = numerator;
        _denominator = denominator;
    }

    public String toString() {
        return _numerator + (_denominator == 1 ? "" : "/" + _denominator);
    }
}
