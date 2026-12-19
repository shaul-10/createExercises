public class HotelRoom {
    public static final int MIN_FLOOR = 1;
    public static final int MAX_FLOOR = 20;
    public static final int DEF_FLOOR = 1;
    public static final char MIN_WING = 'A';
    public static final char MAX_WING = 'D';
    public static final char DEF_WING = 'A';

    private int _floor;
    private char _wing;

    public HotelRoom(int floor, char wing) {
        if (validFloor(floor)) {
            _floor = floor;
        } else {
            _floor = DEF_FLOOR;
        }
        if (validWing(wing)) {
            _wing = wing;
        } else {
            _wing = DEF_WING;
        }
    }

    public int getFloor() {
        return _floor;
    }

    public char getWing() {
        return _wing;
    }

    public void setFloor(int floor) {
        if (validFloor(floor)) {
            _floor = floor;
        }
    }

    public void setWing(char wing) {
        if (validWing(wing)) {
            _wing = wing;
        }
    }

    private boolean validFloor(int floor) {
        if (floor >= MIN_FLOOR && floor <= MAX_FLOOR) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validWing(char wing) {
        if (wing >= MIN_WING && wing <= MAX_WING) {
            return true;
        } else {
            return false;
        }
    }
}
