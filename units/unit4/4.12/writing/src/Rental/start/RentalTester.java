public class RentalTester {
    public static void main(String [] args) {
        CalDate d = new CalDate(10, 3, 2027);
        Rental r1 = new Rental("Bike", d, 5);
        assertEquals("test #1 toString", "Bike from 10/03/2027 for 5 days", r1.toString());

        // TODO: aliasing tests for the constructor, getStart and setStart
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
