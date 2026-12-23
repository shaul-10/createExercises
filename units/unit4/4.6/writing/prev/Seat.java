public class Seat {
    public static final int MIN_ROW = 1;
    public static final int MAX_ROW = 30;
    public static final int DEF_ROW = 1;
    public static final int MIN_NUMBER = 1;
    public static final int MAX_NUMBER = 40;
    public static final int DEF_NUMBER = 1;

    private int _row;
    private int _number;

    public Seat(int row, int number) {
        if (validRow(row)) {
            _row = row;
        } else {
            _row = DEF_ROW;
        }
        if (validNumber(number)) {
            _number = number;
        } else {
            _number = DEF_NUMBER;
        }
    }

    public String toString() {
        return "row " + _row + " seat " + _number;
    }

    public int getRow() {
        return _row;
    }

    public int getNumber() {
        return _number;
    }

    public void setRow(int row) {
        if (validRow(row)) {
            _row = row;
        }
    }

    public void setNumber(int number) {
        if (validNumber(number)) {
            _number = number;
        }
    }

    private boolean validRow(int row) {
        if (row >= MIN_ROW && row <= MAX_ROW) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validNumber(int number) {
        if (number >= MIN_NUMBER && number <= MAX_NUMBER) {
            return true;
        } else {
            return false;
        }
    }

    public boolean equals(Seat other) {
        if (_row == other._row && _number == other._number) {
            return true;
        } else {
            return false;
        }
    }

    public boolean before(Seat other) {
        return _row < other._row || (_row == other._row && _number < other._number);
    }

    public boolean sameRow(Seat other) {
        return _row == other._row;
    }

    public Seat getNext() {
        return getNext(1);
    }

    public Seat getNext(int seats) {
        int place = (_row - 1) * MAX_NUMBER + (_number - 1) + seats;
        return new Seat(place / MAX_NUMBER + 1, place % MAX_NUMBER + 1);
    }

    public int distance(Seat other) {
        int place = (_row - 1) * MAX_NUMBER + _number;
        int otherPlace = (other._row - 1) * MAX_NUMBER + other._number;
        return Math.abs(place - otherPlace);
    }
}
