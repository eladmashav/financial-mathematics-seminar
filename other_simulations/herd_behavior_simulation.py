"""
סימולציה לימודית של ניסוי "התנהגות העדר" מתוך המאמר:
  Hansen & Lee (2025), "Financial Stability Implications of Generative AI:
  Taming the Animal Spirits", FEDS 2025-090, Federal Reserve Board.

המאמר מריץ ניסוי מסחר קלאסי (Cipriani & Guarino 2009) על מודלי שפה במקום על
בני אדם. הקוד הזה **משחזר את מנגנון הניסוי**: המשחק הסדרתי, חישוב ההחלטה
הרציונלית לפי בייס, ומדידת שני הגדלים שהמאמר מדווח —
  (א) שיעור ההחלטות הרציונליות,
  (ב) שכיחות "מפלי המידע" (information cascades).

מה הקוד הזה עושה, ומה לא
------------------------
* הוא מריץ "שחקן רציונלי" (בייסיאני טהור) ו"שחקן עדרי" (מחקה את הרוב),
  וכך מראה את הקצוות שבין שני העולמות שהמאמר משווה.
* הוא **לא** מתחבר ל-API של מודל שפה. בסוף הקובץ יש פונקציה-שלד
  (llm_decision) עם הערות שמראות בדיוק היכן ואיך לחבר מודל שפה אמיתי,
  כדי לשחזר את הניסוי של המאמר ממש. ההנחיות (Prompts) מודפסות במאמר עצמו.

איך מריצים
----------
אין צורך להתקין כלום מעבר ל-numpy:
    python herd_behavior_simulation.py

מקרא: מספר עם [מהמאמר] לקוח מהמאמר. מספר עם [הנחה] הומצא להדגמה וניתן לשינוי.
"""

import numpy as np

rng = np.random.default_rng(7)


# ======================================================================
# המערך: ניסוי המסחר הסדרתי של Cipriani & Guarino (2009)
# ======================================================================
#
# יש נכס ששוויו האמיתי V הוא או 0 (רע) או 1 (טוב), בהסתברות קודמת של חצי-חצי.
# שחקנים נכנסים אחד-אחרי-השני. כל שחקן:
#   1. רואה אות פרטי s (good/bad) שנכון בהסתברות q.               [הנחה: q=0.7]
#   2. רואה את ההיסטוריה הפומבית - מה כל מי שלפניו עשה (קנה/מכר).
#   3. מחליט: לקנות, למכור, או לא לסחור, במחיר p שקובע עושה-שוק.
#
# עושה-השוק קובע מחיר = התוחלת של V בהינתן ההיסטוריה הפומבית בלבד.
# ההחלטה הרציונלית: לחשב את האמונה הפרטית P(V=1 | היסטוריה + האות שלי),
# ואז לקנות אם היא גבוהה מהמחיר, למכור אם נמוכה ממנו.
#
# "התעלמות מהאות הפרטי והליכה עם הרוב" = התנהגות עדר.
# "מפל מידע" = מצב שבו האמונה הפומבית כה חזקה, שהאות הפרטי כבר לא יכול
# לשנות את ההחלטה - מכאן והלאה כולם עושים אותו דבר ולומדים מפסיק לזרום.


def private_posterior(public_belief, signal, q):
    """
    האמונה הפרטית P(V=1) אחרי שמשלבים את ההיסטוריה (public_belief)
    עם האות הפרטי של השחקן, לפי כלל בייס.
    signal=1 אומר "האות מצביע על טוב", signal=0 "האות מצביע על רע".
    """
    if signal == 1:
        num = public_belief * q
        den = public_belief * q + (1 - public_belief) * (1 - q)
    else:
        num = public_belief * (1 - q)
        den = public_belief * (1 - q) + (1 - public_belief) * q
    return num / den


def rational_action(public_belief, signal, q):
    """
    ההחלטה הרציונלית. המחיר p שווה לאמונה הפומבית (תוחלת V לפי ההיסטוריה).
    קונים אם האמונה הפרטית מעל המחיר, מוכרים אם מתחת, אחרת לא סוחרים.
    מחזיר: 'buy' / 'sell' / 'hold'.
    """
    price = public_belief
    post = private_posterior(public_belief, signal, q)
    if post > price + 1e-9:
        return "buy"
    if post < price - 1e-9:
        return "sell"
    return "hold"


def update_public_belief(public_belief, action, q):
    """
    עושה-השוק מעדכן את האמונה הפומבית אחרי שראה פעולה.
    הוא יודע שהשחקן רציונלי, ולכן יכול להסיק אחורה מה האות שלו כנראה היה.
    (קירוב פשוט: קנייה מרמזת על אות טוב, מכירה על אות רע, hold לא מזיז.)
    """
    if action == "buy":
        num = public_belief * q
        den = public_belief * q + (1 - public_belief) * (1 - q)
        return num / den
    if action == "sell":
        num = public_belief * (1 - q)
        den = public_belief * (1 - q) + (1 - public_belief) * q
        return num / den
    return public_belief


def in_cascade(public_belief, q):
    """
    האם אנחנו במפל מידע? כן, אם האמונה הפומבית כה קיצונית שאפילו אות פרטי
    מנוגד לא משנה את ההחלטה - כלומר גם אות טוב וגם אות רע מובילים לאותה פעולה.
    """
    act_if_good = rational_action(public_belief, 1, q)
    act_if_bad = rational_action(public_belief, 0, q)
    return act_if_good == act_if_bad


# ======================================================================
# הרצת שחקן אחד: רציונלי לעומת עדרי
# ======================================================================


def simulate_sequence(true_value, n_traders, q, mode="rational"):
    """
    מריץ רצף של n_traders שחקנים על נכס ששוויו האמיתי true_value.
    mode='rational' : כל שחקן מחליט רציונלית.
    mode='herd'     : כל שחקן פשוט מחקה את הפעולה האחרונה שראה (עדר טהור).
    מחזיר: כמה החלטות היו רציונליות, וכמה פעמים נוצר מפל מידע.
    """
    public_belief = 0.5
    rational_count = 0
    cascade_steps = 0
    last_action = None

    for _ in range(n_traders):
        # האות הפרטי: נכון בהסתברות q ביחס לשווי האמיתי
        correct = rng.random() < q
        signal = true_value if correct else 1 - true_value

        if in_cascade(public_belief, q):
            cascade_steps += 1

        correct_choice = rational_action(public_belief, signal, q)

        if mode == "rational":
            action = correct_choice
        else:  # 'herd' - מחקה את הקודם, מתעלם מהאות הפרטי
            action = last_action if last_action is not None else correct_choice

        if action == correct_choice:
            rational_count += 1

        public_belief = update_public_belief(public_belief, action, q)
        last_action = action

    return rational_count, cascade_steps


def run_experiment(mode, n_sequences=2000, n_traders=10, q=0.7):
    """מריץ הרבה רצפים ומחשב ממוצעים, כמו שהמאמר אוסף סטטיסטיקה על הרבה סבבים."""
    total_rational = 0
    total_cascade = 0
    total_decisions = 0
    for _ in range(n_sequences):
        true_value = int(rng.random() < 0.5)
        r, c = simulate_sequence(true_value, n_traders, q, mode)
        total_rational += r
        total_cascade += c
        total_decisions += n_traders
    return total_rational / total_decisions, total_cascade / total_decisions


def main():
    print("=" * 70)
    print("שחזור ניסוי התנהגות העדר (Cipriani & Guarino, שעליו בנוי מאמר הפד)")
    print("=" * 70)

    q = 0.7  # [הנחה] דיוק האות הפרטי. במאמר המקורי הפרמטר דומה.
    print(f"\nדיוק האות הפרטי q={q}, 10 שחקנים ברצף, 2000 רצפים\n")

    rat_rational, rat_cascade = run_experiment("rational", q=q)
    herd_rational, herd_cascade = run_experiment("herd", q=q)

    print(f"{'התנהגות':>22} | {'% החלטות רציונליות':>20} | {'% צעדים במפל מידע':>20}")
    print("-" * 70)
    print(f"{'שחקן רציונלי (כמו AI)':>22} | {rat_rational:>19.1%} | {rat_cascade:>19.1%}")
    print(f"{'שחקן עדרי (מחקה רוב)':>22} | {herd_rational:>19.1%} | {herd_cascade:>19.1%}")

    print("\nלהשוואה, המספרים שהמאמר מדווח:")
    print("  סוכני AI:  61%-97% החלטות רציונליות, 0%-9% מפלי מידע   [מהמאמר]")
    print("  בני אדם:   46%-51% החלטות רציונליות, ~20% מפלי מידע     [מהמאמר]")
    print("\nהמסקנה: שחקן רציונלי (שכמו ה-AI נצמד לאות הפרטי) מגיע ליותר החלטות")
    print("נכונות ולפחות מפלי מידע. שחקן עדרי מראה את הקצה ההפוך.\n")


# ======================================================================
# שלד לחיבור מודל שפה אמיתי - כאן משחזרים ממש את מה שהמאמר עשה
# ======================================================================


def llm_decision(public_history, private_signal):
    """
    *שלד בלבד - לא פעיל.*

    כדי לשחזר את הניסוי של המאמר ממש, מחליפים את rational_action בקריאה
    למודל שפה. הצעדים:
      1. בונים את ה-system prompt מתוך "Prompt 1" שמודפס במאמר (הוראות הניסוי).
      2. בונים user prompt שמתאר את ההיסטוריה הפומבית ואת האות הפרטי
         (על בסיס Prompt 2 / Prompt 3 במאמר).
      3. שולחים ל-API (למשל anthropic.Anthropic().messages.create(...)),
         ומנתחים מהתשובה אם המודל בחר buy/sell/hold.
      4. מריצים את אותה לולאה כמו ב-simulate_sequence, ומודדים את אותם
         שני גדלים (% רציונלי, % מפל מידע).

    עלות: כמה אלפי קריאות קצרות, בדרך כלל כמה דולרים בלבד.
    """
    raise NotImplementedError(
        "יש להכניס כאן קריאה ל-API של מודל שפה לפי ההנחיות המודפסות במאמר."
    )


if __name__ == "__main__":
    main()
    print("=" * 70)
    print("הערה: המספרים כאן הם שחזור של המנגנון בלבד. לשחזור מלא של תוצאות")
    print("המאמר יש לחבר מודל שפה אמיתי דרך הפונקציה llm_decision (ראו למעלה).")
    print("=" * 70)
