/*
 * DocCheck - checks the documentation comments of a class (in any IDE: it finds the source file
 * in the project folder, in src/, or in the folder of a package).
 *
 * Do not change this file, and you do not need to read it: it uses Java that is not
 * part of the course. The run file calls it after its checks, for example:
 *     DocCheck.check("Seat", "class", "Seat(int, int)", "getRow()", "MAX_ROW");
 * It reads Seat.java as text and prints a line for every requirement:
 *     Seat(int row, int number) : @param number    X FAIL
 */
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class DocCheck {

    // the start of a declaration line, maybe with a /** */ comment before it on the same line
    // the file was found by the search in subfolders (not in a usual place): its path is printed
    private static boolean searched = false;

    private static final String LINE = "(?m)^[ \\t]*(?:/\\*\\*.*?\\*/[ \\t]*)?";

    /**
     * Checks the documentation of the given members of a class and prints the results.
     * @param cls the name of the class (its source file is cls + ".java")
     * @param members "class", a method or constructor as "name(type, type)", or a constant name
     */
    public static void check(String cls, String... members) {
        System.out.println("Documentation of " + cls + ".java:");
        List<File> found = find(cls + ".java");
        if (found.isEmpty()) {
            System.out.println("  " + cls + ".java was not found - open the project folder that has "
                + cls + ".java and run again (the documentation was not checked)");
            return;
        }
        if (found.size() > 1) {
            System.out.println("  there is more than one " + cls + ".java in this folder - open only the folder"
                + " of this exercise and run again (the documentation was not checked):");
            for (File f : found) {
                System.out.println("    " + f.getPath());
            }
            return;
        }
        File file = found.get(0);
        if (searched) {
            System.out.println("  (the file checked: " + file.getAbsolutePath() + ")");
        }
        String src;
        try {
            src = new String(Files.readAllBytes(file.toPath()), StandardCharsets.UTF_8);
        } catch (Exception e) {
            System.out.println("  " + cls + ".java cannot be read (the documentation was not checked)");
            return;
        }
        for (String m : members) {
            checkMember(cls, src, m.trim());
        }
    }

    // the source file, in any common project layout (BlueJ, IntelliJ, Eclipse, NetBeans, VS Code,
    // Maven/Gradle, the command line): next to the classes or in the src/ of their project, in the
    // folder the program runs in or in its src/; otherwise a limited search down from that folder
    // (a class in a package). More than one file found: the caller does not guess.
    private static List<File> find(String name) {
        List<File> places = new ArrayList<>();
        File here = new File(System.getProperty("user.dir")).getAbsoluteFile();
        File classes = null;
        try {
            classes = new File(DocCheck.class.getProtectionDomain().getCodeSource().getLocation().toURI())
                .getAbsoluteFile();
            places.add(classes);
            File d = classes.getAbsoluteFile().getParentFile();
            for (int up = 1; up <= 4 && d != null; up++, d = d.getParentFile()) {
                places.add(new File(d, "src"));
                places.add(new File(d, "src/main/java"));
            }
        } catch (Exception e) {
            // no class location: the folder the program runs in is enough
        }
        places.add(here);
        places.add(new File(here, "src"));
        places.add(new File(here, "src/main/java"));
        List<File> found = new ArrayList<>();
        for (File d : places) {
            File f = new File(d, name);
            if (f.isFile()) {
                found.add(f);
                return found;
            }
        }
        searched = true;
        int[] budget = {3000};                    // folders: a limit, so a search from a big folder is short
        search(here, name, 5, budget, found);
        if (found.isEmpty()) {
            // a package, run from the folder of the classes: the src/ of the project above
            for (File start : new File[] {classes, here.getParentFile()}) {
                File d = start;
                for (int up = 0; up <= 3 && d != null && found.isEmpty(); up++, d = d.getParentFile()) {
                    if (new File(d, "src").isDirectory()) {
                        search(new File(d, "src"), name, 6, budget, found);
                    }
                }
            }
        }
        return found;
    }

    // every file with this name in a folder and its subfolders (up to depth levels down)
    private static void search(File dir, String name, int depth, int[] budget, List<File> found) {
        File[] list = dir.listFiles();
        if (list == null || depth < 0 || budget[0]-- <= 0 || found.size() >= 5) {
            return;
        }
        for (File f : list) {
            if (f.isFile() && f.getName().equals(name)) {
                found.add(f);
            }
        }
        for (File f : list) {
            if (f.isDirectory() && !f.getName().startsWith(".")) {
                search(f, name, depth - 1, budget, found);
            }
        }
    }

    private static void checkMember(String cls, String src, String member) {
        Matcher decl;
        String label;
        List<String> params = new ArrayList<>();
        boolean returns = false;
        if (member.equals("class")) {
            decl = Pattern.compile(LINE + "public\\s+class\\s+" + cls + "\\b").matcher(src);
            label = "class " + cls;
        } else if (member.contains("(")) {
            String name = member.substring(0, member.indexOf('(')).trim();
            String inside = member.substring(member.indexOf('(') + 1, member.lastIndexOf(')')).trim();
            StringBuilder re = new StringBuilder(LINE + "((?:[\\w<>\\[\\]]+\\s+)*)" + name + "\\s*\\(\\s*");
            String[] types = inside.isEmpty() ? new String[0] : inside.split(",");
            for (int i = 0; i < types.length; i++) {
                re.append(i > 0 ? "\\s*,\\s*" : "").append(Pattern.quote(types[i].trim()))
                  .append("\\s+(\\w+)");
            }
            re.append("\\s*\\)\\s*\\{");
            decl = Pattern.compile(re.toString()).matcher(src);
            label = member;
            if (decl.find()) {
                String[] before = decl.group(1).trim().split("\\s+");
                String type = before.length > 0 ? before[before.length - 1] : "";
                returns = !name.equals(cls) && !type.equals("void") && !type.isEmpty();
                StringBuilder lab = new StringBuilder(name + "(");
                for (int i = 0; i < types.length; i++) {
                    params.add(decl.group(i + 2));
                    lab.append(i > 0 ? ", " : "").append(types[i].trim()).append(" ").append(decl.group(i + 2));
                }
                label = lab + ")";
                decl.reset();
            }
        } else {
            decl = Pattern.compile(LINE + "(?:\\w+\\s+)*(?:static\\s+final|final\\s+static)\\s+[\\w<>\\[\\]]+\\s+"
                + member + "\\b").matcher(src);
            label = member;
        }
        if (!decl.find()) {
            print(label + " : not found in " + cls + ".java", false);
            return;
        }
        int at = decl.start();
        int end = decl.group().indexOf("*/");
        if (decl.group().trim().startsWith("/**") && end >= 0) {
            at += end + 2;                        // the comment is on the line of the declaration
        }
        String comment = commentBefore(src, at);
        print(label + " : has a description", comment != null && !description(comment).isEmpty());
        if (member.equals("class")) {
            print(label + " : @author", hasTag(comment, "@author"));
            print(label + " : @version", hasTag(comment, "@version"));
        }
        for (String p : params) {
            print(label + " : @param " + p, hasTag(comment, "@param\\s+" + p));
        }
        if (returns) {
            print(label + " : @return", hasTag(comment, "@return"));
        }
    }

    // the /** */ comment above a declaration (// lines and blank lines between are skipped), or null
    private static String commentBefore(String src, int at) {
        String before = src.substring(0, at).replaceAll("\\s+$", "");
        while (true) {
            int nl = before.lastIndexOf('\n');
            if (!before.substring(nl + 1).trim().startsWith("//")) {
                break;
            }
            before = before.substring(0, Math.max(nl, 0)).replaceAll("\\s+$", "");
        }
        if (!before.endsWith("*/")) {
            return null;
        }
        int start = before.lastIndexOf("/*");
        if (start < 0 || !before.startsWith("/**", start) || start + 3 > before.length() - 2) {
            return null;                          // not a documentation comment (or /**/)
        }
        return before.substring(start + 3, before.length() - 2);
    }

    // the text of a comment before its first tag
    private static String description(String comment) {
        StringBuilder text = new StringBuilder();
        for (String line : comment.split("\n")) {
            String s = line.trim().replaceFirst("^\\*", "").trim();
            if (s.startsWith("@")) {
                break;
            }
            text.append(s);
        }
        return text.toString().trim();
    }

    // a tag followed by some text (on its line or on the next lines, before the next tag)
    private static boolean hasTag(String comment, String tag) {
        if (comment == null) {
            return false;
        }
        Matcher m = Pattern.compile(tag + "(?=\\s|$)").matcher(comment);
        if (!m.find()) {
            return false;
        }
        String[] lines = comment.substring(m.end()).split("\n");
        for (int i = 0; i < lines.length; i++) {
            String text = lines[i].trim().replaceFirst("^\\*", "").trim();
            if (i > 0 && text.startsWith("@")) {
                return false;
            }
            if (!text.isEmpty()) {
                return true;
            }
        }
        return false;
    }

    private static void print(String line, boolean pass) {
        System.out.println("  " + line + "    " + (pass ? "V PASS" : "X FAIL"));
    }
}
