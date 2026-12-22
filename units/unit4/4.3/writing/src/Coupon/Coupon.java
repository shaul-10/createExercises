public class Coupon {
    public static final int MIN_PERCENT = 5;
    public static final int MAX_PERCENT = 50;
    public static final int DEF_PERCENT = 10;

    private String _code;
    private int _percent;

    public Coupon(String code, int percent) {
        _code = code;
        if (validPercent(percent)) {
            _percent = percent;
        } else {
            _percent = DEF_PERCENT;
        }
    }

    public String getCode() {
        return _code;
    }

    public int getPercent() {
        return _percent;
    }

    public void setPercent(int percent) {
        if (validPercent(percent)) {
            _percent = percent;
        }
    }

    public boolean equals(Coupon other) {
        if (_code.equals(other._code)) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validPercent(int percent) {
        if (percent >= MIN_PERCENT && percent <= MAX_PERCENT) {
            return true;
        } else {
            return false;
        }
    }
}
