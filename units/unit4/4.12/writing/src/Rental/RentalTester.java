/**
 * Automated aliasing tests for the class Rental: the constructor that receives a CalDate,
 * getStart and setStart.
 * Every test prints one line: msg : exp=..., act=... - pass (or - Error).
 */
public class RentalTester {
    public static void main(String [] args) {
        CalDate d = new CalDate(10, 3, 2027);
        Rental r1 = new Rental("Bike", d, 5);
        assertEquals("test #1 toString", "Bike from 10/03/2027 for 5 days", r1.toString());

        // the constructor
        d.setDay(20);
        assertEquals("test #2 constructor aliasing", "10/03/2027", r1.getStart().toString());

        // getStart
        CalDate s = r1.getStart();
        s.setMonth(7);
        assertEquals("test #3 getStart aliasing", 3, r1.getStart().getMonth());

        // setStart
        CalDate nd = new CalDate(1, 4, 2027);
        r1.setStart(nd);
        assertEquals("test #4 setStart", "01/04/2027", r1.getStart().toString());
        nd.setYear(2030);
        assertEquals("test #5 setStart aliasing", 2027, r1.getStart().getYear());
        assertEquals("test #6 return date", "06/04/2027", r1.getReturnDate().toString());
    }

    public static void assertEquals(String msg, int exp, int act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }

    public static void assertEquals(String msg, String exp, String act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp.equals(act) ? " - pass" : " - Error");
    }
}
