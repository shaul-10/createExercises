/**
 * The class Rental (Rental.java, with CalDate.java) is the story class from the previous
 * chapter, given: do not change it.
 * Write aliasing tests for three members of the class: the constructor that receives
 * a CalDate, getStart and setStart. The methods assertEquals are ready, and the first test
 * is written as an example.
 *
 * Check yourself:
 * - With the given Rental.java every line ends with - pass.
 * - The folder bug holds another Rental.java, with a bug. Put it in place of the given file
 *   and run again: at least one line must end with - Error.
 */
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
