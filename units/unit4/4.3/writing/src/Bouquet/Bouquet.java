public class Bouquet {
    public static final int MIN_STEMS = 1;
    public static final int MAX_STEMS = 50;
    public static final int DEF_STEMS = 12;

    private String _flower;
    private int _stems;
    private boolean _wrapped;

    public Bouquet(String flower, int stems, boolean wrapped) {
        _flower = flower;
        if (validStems(stems)) {
            _stems = stems;
        } else {
            _stems = DEF_STEMS;
        }
        _wrapped = wrapped;
    }

    public String getFlower() {
        return _flower;
    }

    public int getStems() {
        return _stems;
    }

    public boolean getWrapped() {
        return _wrapped;
    }

    public void setStems(int stems) {
        if (validStems(stems)) {
            _stems = stems;
        }
    }

    public boolean equals(Bouquet other) {
        if (_flower.equals(other._flower) && _stems == other._stems && _wrapped == other._wrapped) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validStems(int stems) {
        if (stems >= MIN_STEMS && stems <= MAX_STEMS) {
            return true;
        } else {
            return false;
        }
    }
}
