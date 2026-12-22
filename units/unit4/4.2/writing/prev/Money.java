public class Money {
    private int _shekels;
    private int _agorot;

    public Money(int shekels, int agorot) {
        _shekels = shekels;
        _agorot = agorot;
    }

    public String toString() {
        String agorot = "" + _agorot;
        if (_agorot < 10) {
            agorot = "0" + agorot;
        }
        return _shekels + "." + agorot;
    }
}
