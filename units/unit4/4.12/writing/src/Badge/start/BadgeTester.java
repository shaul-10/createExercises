/**
 * The class Badge (Badge.java, with Version.java) is given: do not change it.
 * The method assertEquals is ready. In main, write a test for every row of the test table
 * in the exercise: tests of equals and of newerThan.
 *
 * Check yourself:
 * - With the given Badge.java every line ends with - pass.
 * - The folder bug holds another Badge.java, with a bug. Put it in place of the given file
 *   and run again: at least one line must end with - Error.
 */
public class BadgeTester {
    public static void main(String [] args) {
        Badge b1 = new Badge("Notes", 2, 4, 1);
        String part = "No";
        Badge b2 = new Badge(part + "tes", 2, 4, 1);

        // TODO: the tests of the table
    }

    public static void assertEquals(String msg, boolean exp, boolean act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }
}
