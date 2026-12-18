public class CalDate {
    private int _day;
    private int _month;
    private int _year;

    public CalDate(int day, int month, int year) {
        _day = day;
        _month = month;
        _year = year;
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
}
