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
