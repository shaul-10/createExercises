public class Cabin {
    public static final int MIN_CABIN = 1;
    public static final int MAX_CABIN = 24;
    public static final int DEF_CABIN = 1;

    private int _number;

    public Cabin(int number) {
        if (number >= MIN_CABIN && number <= MAX_CABIN) {
            _number = number;
        } else {
            _number = DEF_CABIN;
        }
    }

    public Cabin getNext() {
        return new Cabin(_number % MAX_CABIN + 1);
    }

    public Cabin getNext(int steps) {
        return new Cabin((_number - 1 + steps) % MAX_CABIN + 1);
    }

    public int stepsTo(Cabin other) {
        return (other._number - _number + MAX_CABIN) % MAX_CABIN;
    }

    public String toString() {
        return "cabin " + _number;
    }
}
