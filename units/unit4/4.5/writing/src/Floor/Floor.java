public class Floor {
    public static final int MIN_FLOOR = -2;
    public static final int MAX_FLOOR = 20;
    public static final int DEF_FLOOR = 0;

    private int _number;

    public Floor(int number) {
        if (number >= MIN_FLOOR && number <= MAX_FLOOR) {
            _number = number;
        } else {
            _number = DEF_FLOOR;
        }
    }

    public int getNumber() {
        return _number;
    }

    public Floor up() {
        if (_number < MAX_FLOOR) {
            return new Floor(_number + 1);
        }
        return new Floor(_number);
    }

    public Floor down() {
        if (_number > MIN_FLOOR) {
            return new Floor(_number - 1);
        }
        return new Floor(_number);
    }

    public int floorsTo(Floor other) {
        return Math.abs(_number - other.getNumber());
    }

    public String toString() {
        return "floor " + _number;
    }
}
