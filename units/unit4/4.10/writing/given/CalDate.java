/**
 * A date in a simple calendar, where every month has MAX_DAY days.
 * @author Java course
 * @version 1.0
 */
public class CalDate {
    /** The first day of a month */
    public static final int MIN_DAY = 1;
    /** The last day of every month */
    public static final int MAX_DAY = 30;
    /** Default day, used when the day is out of range */
    public static final int DEF_DAY = 1;
    /** The first month of a year */
    public static final int MIN_MONTH = 1;
    /** The last month of a year */
    public static final int MAX_MONTH = 12;
    /** Default month, used when the month is out of range */
    public static final int DEF_MONTH = 1;
    /** The first valid year. There is no last year */
    public static final int MIN_YEAR = 2000;
    /** Default year, used when the year is not valid */
    public static final int DEF_YEAR = MIN_YEAR;

    private int _day;
    private int _month;
    private int _year;

    /**
     * Constructs a date with the given day, month and year.
     * @param day the day, from MIN_DAY to MAX_DAY. If out of range, it is set to DEF_DAY
     * @param month the month, from MIN_MONTH to MAX_MONTH. If out of range, it is set to DEF_MONTH
     * @param year the year. If less than MIN_YEAR, it is set to DEF_YEAR
     */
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

    /**
     * Constructs a copy of another date.
     * @param other the date to copy
     */
    public CalDate(CalDate other) {
        _day = other._day;
        _month = other._month;
        _year = other._year;
    }

    /**
     * Returns the date as a string.
     * @return two digits of the day, two digits of the month and the year, such as: 05/03/2027
     */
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

    /**
     * Returns the day.
     * @return the day of the month
     */
    public int getDay() {
        return _day;
    }

    /**
     * Returns the month.
     * @return the month as a number
     */
    public int getMonth() {
        return _month;
    }

    /**
     * Returns the year.
     * @return the year
     */
    public int getYear() {
        return _year;
    }

    /**
     * Changes the day.
     * @param day the new day, from MIN_DAY to MAX_DAY.
     * If out of range, nothing changes
     */
    public void setDay(int day) {
        if (validDay(day)) {
            _day = day;
        }
    }

    /**
     * Changes the month.
     * @param month the new month, from MIN_MONTH to MAX_MONTH.
     * If out of range, nothing changes
     */
    public void setMonth(int month) {
        if (validMonth(month)) {
            _month = month;
        }
    }

    /**
     * Changes the year.
     * @param year the new year.
     * If less than MIN_YEAR, nothing changes
     */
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

    /**
     * Checks if this date and another one are the same.
     * @param other the other date
     * @return true if the day, the month and the year are the same, false otherwise
     */
    public boolean equals(CalDate other) {
        if (_day == other._day && _month == other._month && _year == other._year) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this date is earlier than another one.
     * @param other the other date
     * @return true if this date is earlier. false if it is later or if the dates are the same
     */
    public boolean before(CalDate other) {
        return _year < other._year
            || (_year == other._year && _month < other._month)
            || (_year == other._year && _month == other._month && _day < other._day);
    }

    /**
     * Checks if this date is later than another one.
     * @param other the other date
     * @return true if this date is later. false if it is earlier or if the dates are the same
     */
    public boolean after(CalDate other) {
        return other.before(this);
    }

    /**
     * Returns the next day. This date does not change.
     * @return a new date, one day after this one. It can be in the next month or in the next year
     */
    public CalDate getNext() {
        return getNext(1);
    }

    /**
     * Returns the date after the given number of days. This date does not change.
     * Every month has MAX_DAY days.
     * @param days the number of days to move forward. It is assumed that it is not negative
     * @return a new date. It can be in another month or in another year
     */
    public CalDate getNext(int days) {
        int total = daysFromStart() + days;
        return new CalDate(total % MAX_DAY + 1, total / MAX_DAY % MAX_MONTH + 1,
                total / (MAX_DAY * MAX_MONTH));
    }

    /**
     * Returns the difference between this date and another one. Every month has MAX_DAY days.
     * @param other the other date
     * @return the number of days between the two dates, always positive or 0
     */
    public int difference(CalDate other) {
        return Math.abs(daysFromStart() - other.daysFromStart());
    }

    private int daysFromStart() {
        return _year * MAX_MONTH * MAX_DAY + (_month - 1) * MAX_DAY + (_day - 1);
    }
}
