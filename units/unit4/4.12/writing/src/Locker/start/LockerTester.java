public class LockerTester {
    public static void main(String [] args) {
        Locker l1 = new Locker(1, 3, 1, 5000);
        assertEquals("test #1 number MIN_NUMBER", 1, l1.getNumber());
        Locker l2 = new Locker(200, 3, 1, 5000);
        assertEquals("test #2 number MAX_NUMBER", 200, l2.getNumber());

        // TODO: the other tests of the table
    }

    public static void assertEquals(String msg, int exp, int act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }
}
