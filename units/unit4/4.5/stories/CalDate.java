public class CalDate {
    public static final int MIN_DAY = 1;
    public static final int MAX_DAY = 30;
    public static final int DEF_DAY = 1;
    public static final int MIN_MONTH = 1;
    public static final int MAX_MONTH = 12;
    public static final int DEF_MONTH = 1;
    public static final int MIN_YEAR = 2000;
    public static final int DEF_YEAR = MIN_YEAR;

    private int _day;
    private int _month;
    private int _year;

    public CalDate(int day, int month, int year) {
        if (validDay(day)) {
            _day = day;
        } else {
            _day = DEF_DAY;
        }
        if (validMonth(month)) {
            _month = month;
        } else {
            _month = DEF_MONTH;
        }
        if (validYear(year)) {
            _year = year;
        } else {
            _year = DEF_YEAR;
        }
    }

    public String toString() {
        String day = "" + _day;
        String month = "" + _month;
        if (_day < 10) {
            day = "0" + day;
        }
        if (_month < 10) {
            month = "0" + month;
        }
        return day + "/" + month + "/" + _year;
    }

    public int getDay() {
        return _day;
    }

    public int getMonth() {
        return _month;
    }

    public int getYear() {
        return _year;
    }

    public void setDay(int day) {
        if (validDay(day)) {
            _day = day;
        }
    }

    public void setMonth(int month) {
        if (validMonth(month)) {
            _month = month;
        }
    }

    public void setYear(int year) {
        if (validYear(year)) {
            _year = year;
        }
    }

    private boolean validDay(int day) {
        if (day >= MIN_DAY && day <= MAX_DAY) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validMonth(int month) {
        if (month >= MIN_MONTH && month <= MAX_MONTH) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validYear(int year) {
        if (year >= MIN_YEAR) {
            return true;
        } else {
            return false;
        }
    }

    public boolean equals(CalDate other) {
        if (_day == other._day && _month == other._month && _year == other._year) {
            return true;
        } else {
            return false;
        }
    }

    public boolean before(CalDate other) {
        return _year < other._year
            || (_year == other._year && _month < other._month)
            || (_year == other._year && _month == other._month && _day < other._day);
    }

    public boolean after(CalDate other) {
        return other.before(this);
    }

    public CalDate getNext() {
        return getNext(1);
    }

    public CalDate getNext(int days) {
        int total = daysFromStart() + days;
        return new CalDate(total % MAX_DAY + 1, total / MAX_DAY % MAX_MONTH + 1,
                total / (MAX_DAY * MAX_MONTH));
    }

    public int difference(CalDate other) {
        return Math.abs(daysFromStart() - other.daysFromStart());
    }

    private int daysFromStart() {
        return _year * MAX_MONTH * MAX_DAY + (_month - 1) * MAX_DAY + (_day - 1);
    }
}
