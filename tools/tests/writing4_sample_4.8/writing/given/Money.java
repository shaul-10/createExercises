public class Money {
    private int _shekels;
    private int _agorot;

    public Money(int shekels, int agorot) {
        _shekels = shekels;
        _agorot = agorot;
    }

    public Money(Money other) {
        _shekels = other._shekels;
        _agorot = other._agorot;
    }

    public int getShekels() {
        return _shekels;
    }

    public void setShekels(int shekels) {
        _shekels = shekels;
    }

    public String toString() {
        return _shekels + " shekels " + _agorot;
    }
}
