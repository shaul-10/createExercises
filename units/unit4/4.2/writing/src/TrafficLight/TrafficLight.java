public class TrafficLight {
    public static final char RED = 'R';
    public static final char YELLOW = 'Y';
    public static final char GREEN = 'G';
    public static final char DEF_COLOR = RED;
    public static final int MIN_SECONDS = 5;
    public static final int MAX_SECONDS = 120;
    public static final int DEF_SECONDS = 30;

    private char _color;
    private int _seconds;

    public TrafficLight(char color, int seconds) {
        if (validColor(color)) {
            _color = color;
        } else {
            _color = DEF_COLOR;
        }
        if (validSeconds(seconds)) {
            _seconds = seconds;
        } else {
            _seconds = DEF_SECONDS;
        }
    }

    public char getColor() {
        return _color;
    }

    public int getSeconds() {
        return _seconds;
    }

    public void setColor(char color) {
        if (validColor(color)) {
            _color = color;
        }
    }

    public void setSeconds(int seconds) {
        if (validSeconds(seconds)) {
            _seconds = seconds;
        }
    }

    public String toString() {
        return _color + " " + _seconds + "s";
    }

    private boolean validColor(char color) {
        if (color == RED || color == YELLOW || color == GREEN) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validSeconds(int seconds) {
        if (seconds >= MIN_SECONDS && seconds <= MAX_SECONDS) {
            return true;
        } else {
            return false;
        }
    }
}
