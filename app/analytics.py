
from app.database import get_connection


def save_quiz_result(topic: str, score: int, total_questions: int) -> float:
    accuracy_pct = round((score / total_questions) * 100, 2)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO quiz_results (topic, score, total_questions, accuracy_pct)
            VALUES (%s, %s, %s, %s)
            """,
            (topic, score, total_questions, accuracy_pct),
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    return accuracy_pct


def get_performance_analytics() -> dict:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT topic, score, total_questions, accuracy_pct, created_at
            FROM quiz_results
            ORDER BY created_at ASC
            """
        )
        rows = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not rows:
        return {
            "total_quizzes": 0,
            "average_accuracy": 0.0,
            "weak_topics": [],
            "strong_topics": [],
            "readiness_score": 0.0,
            "prediction": "Kam se kam 1 quiz attempt karo taaki progress prediction generate ho sake.",
            "history": [],
        }

    total_quizzes = len(rows)
    avg_accuracy = round(sum(r["accuracy_pct"] for r in rows) / total_quizzes, 2)

    topic_scores: dict[str, list[float]] = {}
    for r in rows:
        topic_scores.setdefault(r["topic"], []).append(r["accuracy_pct"])

    topic_avgs = {
        t: round(sum(vals) / len(vals), 2) for t, vals in topic_scores.items()
    }
    weak_topics = [t for t, avg in topic_avgs.items() if avg < 70.0]
    strong_topics = [t for t, avg in topic_avgs.items() if avg >= 70.0]

    recent = [r["accuracy_pct"] for r in rows[-3:]]
    recent_avg = sum(recent) / len(recent)
    trend_bonus = 5.0 if recent_avg > avg_accuracy else (-3.0 if recent_avg < avg_accuracy else 0.0)
    readiness_score = round(min(100.0, max(0.0, avg_accuracy + trend_bonus)), 2)

    if readiness_score >= 80:
        prediction = "High readiness: Tum next advanced module ya mock assessment ke liye ready ho."
    elif readiness_score >= 60:
        prediction = "Moderate readiness: Weak topics revise karke 2-3 practice quizzes aur do."
    else:
        prediction = "Foundation building stage: Roz 1-2 ghante core concepts aur doubt-solving par focus karo."

    history = [
        {
            "topic": r["topic"],
            "score": r["score"],
            "total_questions": r["total_questions"],
            "accuracy_pct": r["accuracy_pct"],
            "created_at": str(r["created_at"]),
        }
        for r in rows
    ]

    return {
        "total_quizzes": total_quizzes,
        "average_accuracy": avg_accuracy,
        "weak_topics": weak_topics,
        "strong_topics": strong_topics,
        "readiness_score": readiness_score,
        "prediction": prediction,
        "history": history,
    }
