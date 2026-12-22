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

    /**
     * Checks the documentation of the given members of a class and prints the results.
     * @param cls the name of the class (its source file is cls + ".java")
     * @param members "class", a method or constructor as "name(type, type)", or a constant name
     */
    public static void check(String cls, String... members) {
        System.out.println("Documentation of " + cls + ".java:");
        File file = find(cls + ".java");
        if (file == null) {
            System.out.println("  " + cls + ".java was not found - open the project folder that has "
                + cls + ".java and run again (the documentation was not checked)");
            return;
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
    // Maven/Gradle, the command line): the folder the program runs in and the folder of the classes,
    // up to three folders above them, each with src/ and src/main/java/
    private static File find(String name) {
        List<File> roots = new ArrayList<>();
        roots.add(new File(System.getProperty("user.dir")));
        try {
            roots.add(new File(DocCheck.class.getProtectionDomain().getCodeSource().getLocation().toURI()));
        } catch (Exception e) {
            // no class location: the folder the program runs in is enough
        }
        for (File root : roots) {
            File d = root.getAbsoluteFile();
            for (int up = 0; up <= 3 && d != null; up++, d = d.getParentFile()) {
                for (String sub : new String[] {"", "src", "src/main/java"}) {
                    File f = new File(sub.isEmpty() ? d : new File(d, sub), name);
                    if (f.isFile()) {
                        return f;
                    }
                }
            }
        }
        // a class in a package: its file is in a subfolder of the project
        for (File root : roots) {
            File d = root.getAbsoluteFile();
            for (int up = 0; up <= 2 && d != null; up++, d = d.getParentFile()) {
                File f = search(d, name, 6);
                if (f != null) {
                    return f;
                }
            }
        }
        return null;
    }

    // the file in a folder or in its subfolders (up to depth levels down)
    private static File search(File dir, String name, int depth) {
        File[] list = dir.listFiles();
        if (list == null || depth < 0) {
            return null;
        }
        for (File f : list) {
            if (f.isFile() && f.getName().equals(name)) {
                return f;
            }
        }
        for (File f : list) {
            if (f.isDirectory() && !f.getName().startsWith(".")) {
                File found = search(f, name, depth - 1);
                if (found != null) {
                    return found;
                }
            }
        }
        return null;
    }

    private static void checkMember(String cls, String src, String member) {
        Matcher decl;
        String label;
        List<String> params = new ArrayList<>();
        boolean returns = false;
        if (member.equals("class")) {
            decl = Pattern.compile("(?m)^[ \\t]*public\\s+class\\s+" + cls + "\\b").matcher(src);
            label = "class " + cls;
        } else if (member.contains("(")) {
            String name = member.substring(0, member.indexOf('(')).trim();
            String inside = member.substring(member.indexOf('(') + 1, member.lastIndexOf(')')).trim();
            StringBuilder re = new StringBuilder("(?m)^[ \\t]*((?:[\\w<>\\[\\]]+\\s+)*)" + name + "\\s*\\(\\s*");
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
            decl = Pattern.compile("(?m)^[ \\t]*(?:\\w+\\s+)*(?:static\\s+final|final\\s+static)\\s+[\\w<>\\[\\]]+\\s+"
                + member + "\\b").matcher(src);
            label = member;
        }
        if (!decl.find()) {
            print(label + " : not found in " + cls + ".java", false);
            return;
        }
        String comment = commentBefore(src, decl.start());
        print(label + " : has a comment", comment != null && !description(comment).isEmpty());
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

    // the /** */ comment right above a declaration, or null
    private static String commentBefore(String src, int at) {
        String before = src.substring(0, at).replaceAll("\\s+$", "");
        if (!before.endsWith("*/")) {
            return null;
        }
        int start = before.lastIndexOf("/*");
        if (start < 0 || !before.startsWith("/**", start)) {
            return null;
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

    // a tag followed by some text
    private static boolean hasTag(String comment, String tag) {
        return comment != null && Pattern.compile(tag + "[ \\t]+\\S").matcher(comment).find();
    }

    private static void print(String line, boolean pass) {
        System.out.println("  " + line + "    " + (pass ? "V PASS" : "X FAIL"));
    }
}
