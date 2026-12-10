# מדריך עבודה — יצירת סט תרגילי כתיבה (סוג ב׳)

## סקירה כללית

כל פרק מכיל שני סוגי תרגילים:
- **סוג א׳** — שאלות סגורות (JSON → HTML)
- **סוג ב׳** — תרגילי כתיבת קוד (Java → XML → Moodle)

מדריך זה עוסק בסוג ב׳ בלבד.

---

## תוצרים סופיים לכל פרק

| קובץ | תיאור |
|------|--------|
| `Arrays1d_All_Questions.xml` | כל השאלות לייבוא ל-Moodle (עברית) |
| `Arrays1d_All_Questions_ar.xml` | גרסה ערבית (נוצרת על ידי translate_xml.py) |

---

## זרימת עבודה מלאה

```
שלב 1: הצע רשימת תרגילים עם קלוד
          ↓
שלב 2: אשר ועדכן את הרשימה
          ↓
שלב 3: קלוד בונה XML (כולל Java + HTML בעברית)
          ↓
שלב 4: פתח xml_preview_tool.html — צפה בשאלות
          ↓
שלב 5: פתח xml_java_extractor.html — חלץ ובדוק את ה-Java
          ↓
שלב 6: תקן עם קלוד אם צריך
          ↓
שלב 7: הרץ translate_xml.py לקבלת גרסה ערבית
          ↓
שלב 8: ייבא ל-Moodle
```

---

## כלים — מה כל כלי עושה

### 📋 json_preview_tool.html
- **מתי:** לצפייה בשאלות **סגורות** (סוג א׳)
- **קלט:** קובץ `.json`
- **פלט:** תצוגה חזותית של כל שאלה עם תשובה נכונה מסומנת

### 📝 xml_preview_tool.html
- **מתי:** לצפייה בתרגילי **כתיבה** (סוג ב׳)
- **קלט:** קובץ `.xml`
- **פלט:** תיאור השאלה (כפי שרואה הסטודנט ב-Moodle) + קוד Java

### ☕ xml_java_extractor.html
- **מתי:** לחילוץ ובדיקת קבצי ה-Java מה-XML
- **קלט:** קובץ `.xml`
- **פלט:** כל קבצי ה-Java עם syntax highlighting + הורדה בודדת או כ-ZIP

### 🔧 translate_xml.py
- **מתי:** לאחר אישור הגרסה העברית
- **קלט:** `Arrays1d_All_Questions.xml`
- **פלט:** `Arrays1d_All_Questions_ar.xml`
- **הרצה:**
```bash
python3 translate_xml.py --input Arrays1d_All_Questions.xml --key YOUR_API_KEY
```

---

## מוסכמת שמות קבצים

### קובץ XML
```
[UnitName]_All_Questions.xml

דוגמאות:
  Arrays1d_All_Questions.xml     ← פרק 6.1 מערכים חד ממדיים
  Arrays1dOps_All_Questions.xml  ← פרק 6.2 פעולות על מערכים
```

### קבצי Java (בתוך ה-XML)
```
Arrays##_MethodName.java

דוגמאות:
  Arrays01_PrintEveryOther.java
  Arrays02_SumOddValues.java
  Arrays10_CopyEvens.java
```

---

## מבנה קובץ Java

```java
/**
 * Exercise: [Unit] – [Method Description]
 *
 * Write a static method:
 *   public static RETURN_TYPE methodName(PARAMS)
 *
 * [תיאור המשימה באנגלית]
 *
 * Examples:
 *   methodName(...)  -->  ...
 *   methodName(...)  -->  ...
 */
public class Arrays01_MethodName {

    // ============================================================
    // Complete the method below
    // ============================================================
    public static RETURN_TYPE methodName(PARAMS) {
        // TODO: write your solution here

    }

    // ============================================================
    // Tests - do not change
    // ============================================================
    public static void main(String[] args) {
        System.out.println("run methodName(X)    Expected: Y    Actual: "
            + methodName(X) + "    " + (methodName(X) == Y ? "V PASS" : "X FAIL"));
    }
}
```

### כללים לקובץ Java
- כל הטקסט (JavaDoc, הערות, הדפסות) — **באנגלית בלבד** (מניעת בעיות RTL)
- חלק TODO — **ריק לחלוטין**
- טסטים — לפחות 4-5 מקרים, כולל מקרי קצה
- עבור מתודות void שמדפיסות: הצג Expected ואז קרא למתודה
- עבור מתודות עם ערך מוחזר: השתמש בפורמט `V PASS / X FAIL`

---

## ייבוא ל-Moodle

1. כנס ל-Moodle → Question bank → Import
2. בחר: **Moodle XML format**
3. העלה את `Arrays1d_All_Questions.xml`
4. לחץ Import

---

## סדר הכלים לפי שלב

| שלב | כלי | פעולה |
|-----|-----|--------|
| בניה | קלוד | יוצר XML עם כל ה-Java |
| בדיקת שאלות | `xml_preview_tool.html` | צפה בתיאורים העבריים |
| בדיקת קוד | `xml_java_extractor.html` | חלץ ובדוק Java |
| תיקונים | קלוד | עדכן XML |
| תרגום | `translate_xml.py` | צור גרסה ערבית |
| ייבוא | Moodle | Question bank → Import |
