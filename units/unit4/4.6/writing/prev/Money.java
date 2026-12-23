public class Money {
    public static final int MIN_SHEKELS = 0;
    public static final int DEF_SHEKELS = 0;
    public static final int MIN_AGOROT = 0;
    public static final int MAX_AGOROT = 99;
    public static final int DEF_AGOROT = 0;
    public static final int AGOROT_PER_SHEKEL = 100;

    private int _shekels;
    private int _agorot;

    public Money(int shekels, int agorot) {
        if (validShekels(shekels)) {
            _shekels = shekels;
        } else {
            _shekels = DEF_SHEKELS;
        }
        if (validAgorot(agorot)) {
            _agorot = agorot;
        } else {
            _agorot = DEF_AGOROT;
        }
    }

    public String toString() {
        String agorot = "" + _agorot;
        if (_agorot < 10) {
            agorot = "0" + agorot;
        }
        return _shekels + "." + agorot;
    }

    public int getShekels() {
        return _shekels;
    }

    public int getAgorot() {
        return _agorot;
    }

    public void setShekels(int shekels) {
        if (validShekels(shekels)) {
            _shekels = shekels;
        }
    }

    public void setAgorot(int agorot) {
        if (validAgorot(agorot)) {
            _agorot = agorot;
        }
    }

    private boolean validShekels(int shekels) {
        if (shekels >= MIN_SHEKELS) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validAgorot(int agorot) {
        if (agorot >= MIN_AGOROT && agorot <= MAX_AGOROT) {
            return true;
        } else {
            return false;
        }
    }

    public boolean equals(Money other) {
        if (_shekels == other._shekels && _agorot == other._agorot) {
            return true;
        } else {
            return false;
        }
    }

    public boolean cheaper(Money other) {
        return _shekels < other._shekels || (_shekels == other._shekels && _agorot < other._agorot);
    }

    public boolean moreExpensive(Money other) {
        return other.cheaper(this);
    }

    public Money add(Money other) {
        return add(other._shekels, other._agorot);
    }

    public Money add(int shekels, int agorot) {
        int total = _shekels * AGOROT_PER_SHEKEL + _agorot + shekels * AGOROT_PER_SHEKEL + agorot;
        return new Money(total / AGOROT_PER_SHEKEL, total % AGOROT_PER_SHEKEL);
    }

    public Money times(int n) {
        int total = (_shekels * AGOROT_PER_SHEKEL + _agorot) * n;
        return new Money(total / AGOROT_PER_SHEKEL, total % AGOROT_PER_SHEKEL);
    }

    public int difference(Money other) {
        return Math.abs(_shekels * AGOROT_PER_SHEKEL + _agorot - (other._shekels * AGOROT_PER_SHEKEL + other._agorot));
    }
}
