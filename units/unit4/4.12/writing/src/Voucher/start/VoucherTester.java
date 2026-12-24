/**
 * Write automated tests for the class Voucher (Voucher.java, with Money.java and CalDate.java).
 * The classes are given: do not change them.
 *
 * 1. Complete the three methods assertEquals. Each one prints one line:
 *        msg : exp=..., act=... - pass
 *    and - Error in place of - pass when the expected and the actual values are different.
 *    Compare String values with equals.
 * 2. In main, write a test for every row of the test table in the exercise.
 *
 * Check yourself:
 * - With the given Voucher.java every line ends with - pass.
 * - The folder bug holds another Voucher.java, with a bug. Put it in place of the given file
 *   and run again: at least one line must end with - Error.
 *
 * Example of a run (the first tests):
 * test #1 toString : exp=Books4U: 150.00 until 30/12/2027, act=Books4U: 150.00 until 30/12/2027 - pass
 * test #2 amount MIN_SHEKELS : exp=10.00, act=10.00 - pass
 * test #3 amount below MIN_SHEKELS : exp=100.00, act=100.00 - pass
 */
public class VoucherTester {
    public static void main(String [] args) {
        // TODO: a test for every row of the test table
    }

    public static void assertEquals(String msg, int exp, int act) {
        // TODO
    }

    public static void assertEquals(String msg, boolean exp, boolean act) {
        // TODO
    }

    public static void assertEquals(String msg, String exp, String act) {
        // TODO
    }
}
