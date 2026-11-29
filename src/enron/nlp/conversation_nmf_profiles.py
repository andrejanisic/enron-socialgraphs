import csv
import re
import sqlite3
from collections import defaultdict
from pathlib import Path

import numpy as np
import spacy
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer


# ==================================================
# CONFIGURATION
# ==================================================

# Assumes this script is three directories below the project root,
# matching the previous global NMF script. Adjust if moved.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

DB_PATH = PROJECT_ROOT / "data" / "enron_main_characters.sqlite"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "nmf" / "conversations"

N_TOPICS = 15
TOP_TERMS = 15
REPRESENTATIVE_EMAILS = 5
TOP_CONVERSATIONS = 20

MIN_DF = 5
MAX_DF = 0.4
MAX_FEATURES = 20_000
RANDOM_STATE = 42

# Must match the broadcast penalty in the conversation-ranking SQL.
BROADCAST_PENALTY = 50000

CUSTOM_STOPWORDS = set("""
    ect enron com hou
    cc bcc re fw fwd
    subject sent date
    folder original message
    mail email
    www http https
    thanks thank
    fyi claudia kim perlingiere shackleton carol jeff
""".split())


# ==================================================
# SQL
# ==================================================

# Global corpus used to learn the topics. This is deliberately the same
# corpus/filtering approach as the previous global NMF script.
EMAIL_QUERY = """
    SELECT
        e.email_id,
        e.body_clean,
        e.date,
        e.sender_id,
        p.name
    FROM emails e
    LEFT JOIN people p ON p.person_id = e.sender_id
    WHERE e.body_clean IS NOT NULL
      AND TRIM(e.body_clean) != ''
      AND (
          e.message_type IS NULL
          OR e.message_type NOT IN ('automated', 'generated')
      )
    ORDER BY e.email_id
"""

# Select the top conversations using the same pairwise logic as the
# user's SQL query. The score is 2 * min(weighted directions).
TOP_CONVERSATIONS_QUERY = """
WITH email_sizes AS (
    SELECT
        email_id,
        COUNT(DISTINCT recipient_id) AS recipient_count
    FROM recipients
    GROUP BY email_id
),
exchanges AS (
    SELECT
        e.email_id,
        e.sender_id AS person_a,
        r.recipient_id AS person_b,
        es.recipient_count,
        1.0 / (1 + ? * (es.recipient_count - 1)) AS weight
    FROM emails e
    JOIN recipients r ON r.email_id = e.email_id
    JOIN email_sizes es ON es.email_id = e.email_id
    WHERE e.sender_id IS NOT NULL
      AND r.recipient_id IS NOT NULL
      AND e.sender_id != r.recipient_id
      AND (
          e.message_type IS NULL
          OR e.message_type NOT IN ('automated', 'generated')
      )
),
pairs AS (
    SELECT
        MIN(person_a, person_b) AS person_a,
        MAX(person_a, person_b) AS person_b,
        COUNT(*) AS total_emails,
        SUM(CASE WHEN person_a < person_b THEN 1 ELSE 0 END) AS a_to_b,
        SUM(CASE WHEN person_a > person_b THEN 1 ELSE 0 END) AS b_to_a,
        SUM(weight) AS effective_emails,
        SUM(CASE WHEN person_a < person_b THEN weight ELSE 0 END)
            AS weighted_a_to_b,
        SUM(CASE WHEN person_a > person_b THEN weight ELSE 0 END)
            AS weighted_b_to_a,
        AVG(recipient_count) AS avg_recipients
    FROM exchanges
    GROUP BY MIN(person_a, person_b), MAX(person_a, person_b)
),
scored AS (
    SELECT *,
        2.0 * MIN(weighted_a_to_b, weighted_b_to_a)
            / effective_emails AS reciprocity,
        2.0 * MIN(weighted_a_to_b, weighted_b_to_a)
            AS conversation_score
    FROM pairs
)
SELECT
    s.person_a,
    s.person_b,
    pa.name AS person_a_name,
    pb.name AS person_b_name,
    s.total_emails,
    s.a_to_b,
    s.b_to_a,
    s.avg_recipients,
    s.effective_emails,
    s.reciprocity,
    s.conversation_score
FROM scored s
JOIN people pa ON pa.person_id = s.person_a
JOIN people pb ON pb.person_id = s.person_b
ORDER BY s.conversation_score DESC
LIMIT ?
"""

# Retrieve the actual emails forming the selected pairwise conversations.
# One email can belong to several pair conversations if it was sent to
# several people. It receives the same audience-size penalty as above.
CONVERSATION_EMAILS_QUERY = """
WITH email_sizes AS (
    SELECT
        email_id,
        COUNT(DISTINCT recipient_id) AS recipient_count
    FROM recipients
    GROUP BY email_id
)
SELECT DISTINCT
    e.email_id,
    e.sender_id,
    r.recipient_id,
    es.recipient_count,
    1.0 / (1 + ? * (es.recipient_count - 1)) AS weight
FROM emails e
JOIN recipients r ON r.email_id = e.email_id
JOIN email_sizes es ON es.email_id = e.email_id
WHERE e.body_clean IS NOT NULL
  AND TRIM(e.body_clean) != ''
  AND e.sender_id IS NOT NULL
  AND r.recipient_id IS NOT NULL
  AND e.sender_id != r.recipient_id
  AND (
      e.message_type IS NULL
      OR e.message_type NOT IN ('automated', 'generated')
  )
ORDER BY e.email_id
"""


# ==================================================
# LOAD DATA
# ==================================================

def load_global_emails(conn):
    return conn.execute(EMAIL_QUERY).fetchall()


def load_top_conversations(conn):
    rows = conn.execute(
        TOP_CONVERSATIONS_QUERY,
        (BROADCAST_PENALTY, TOP_CONVERSATIONS),
    ).fetchall()

    conversations = []
    for row in rows:
        conversations.append({
            "person_a": row[0],
            "person_b": row[1],
            "person_a_name": row[2] or str(row[0]),
            "person_b_name": row[3] or str(row[1]),
            "total_emails": row[4],
            "a_to_b": row[5],
            "b_to_a": row[6],
            "avg_recipients": row[7],
            "effective_emails": row[8],
            "reciprocity": row[9],
            "conversation_score": row[10],
        })

    return conversations


def load_conversation_email_edges(conn):
    return conn.execute(
        CONVERSATION_EMAILS_QUERY,
        (BROADCAST_PENALTY,),
    ).fetchall()


# ==================================================
# PREPROCESSING
# ==================================================

def clean_raw_text(text):
    text = (text or "").lower()
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b", " ", text)
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"\+?\d[\d\s().-]{7,}\d", " ", text)
    text = re.sub(r"\b\d+\b", " ", text)
    return text


def preprocess_emails(rows, nlp):
    documents = []
    metadata = []

    texts = [clean_raw_text(row[1]) for row in rows]
    print("  Lemmatizing global corpus...")

    for row, doc in zip(rows, nlp.pipe(texts, batch_size=500)):
        email_id, body, date, sender_id, sender_name = row

        tokens = []
        for token in doc:
            if not token.is_alpha or len(token.text) < 2:
                continue
            if token.is_stop:
                continue

            lemma = token.lemma_.lower().strip()
            if len(lemma) < 2 or lemma in CUSTOM_STOPWORDS:
                continue

            tokens.append(lemma)

        if not tokens:
            continue

        documents.append(" ".join(tokens))
        metadata.append({
            "email_id": email_id,
            "date": date,
            "sender_id": sender_id,
            "sender_name": sender_name or str(sender_id),
            "body": body,
        })

    return documents, metadata


# ==================================================
# GLOBAL TF-IDF + NMF
# ==================================================

def build_tfidf(documents):
    vectorizer = TfidfVectorizer(
        tokenizer=str.split,
        preprocessor=None,
        token_pattern=None,
        lowercase=False,
        ngram_range=(1, 2),
        min_df=MIN_DF,
        max_df=MAX_DF,
        max_features=MAX_FEATURES,
        sublinear_tf=True,
        norm="l2",
    )
    X = vectorizer.fit_transform(documents)

    print(f"  TF-IDF matrix: {X.shape}")
    print(f"  Non-zero entries: {X.nnz:,}")
    print(f"  Vocabulary size: {len(vectorizer.get_feature_names_out()):,}")

    return X, vectorizer


def fit_nmf(X):
    print(f"  Fitting one global NMF model with {N_TOPICS} topics...")
    model = NMF(
        n_components=N_TOPICS,
        init="nndsvda",
        random_state=RANDOM_STATE,
        max_iter=400,
    )
    W = model.fit_transform(X)
    H = model.components_

    print(f"  Reconstruction error: {model.reconstruction_err_:.4f}")
    print(f"  Iterations: {model.n_iter_}")
    return model, W, H


def normalize_topic_weights(W):
    row_sums = W.sum(axis=1, keepdims=True)
    return np.divide(W, row_sums, out=np.zeros_like(W), where=row_sums != 0)


# ==================================================
# CONVERSATION TOPIC MIXTURES
# ==================================================

def calculate_conversation_mixes(conversations, edge_rows, email_index, P):
    # Pair key -> list of (email matrix index, broadcast-adjusted weight)
    pair_emails = defaultdict(list)

    selected_pairs = {
        (min(c["person_a"], c["person_b"]), max(c["person_a"], c["person_b"]))
        for c in conversations
    }

    for email_id, sender_id, recipient_id, recipient_count, weight in edge_rows:
        pair = (min(sender_id, recipient_id), max(sender_id, recipient_id))
        if pair not in selected_pairs:
            continue
        idx = email_index.get(email_id)
        if idx is not None:
            pair_emails[pair].append((idx, float(weight)))

    wide_rows = []
    long_rows = []
    conversation_email_rows = []

    for conversation in conversations:
        a, b = conversation["person_a"], conversation["person_b"]
        pair = (min(a, b), max(a, b))
        entries = pair_emails.get(pair, [])

        if not entries:
            print(f"  WARNING: no usable text emails for {pair}")
            continue

        indices = np.array([item[0] for item in entries], dtype=int)
        weights = np.array([item[1] for item in entries], dtype=float)

        # Weighted average of normalized email topic mixtures.
        # Larger recipient lists contribute less, matching the ranking logic.
        mean_mix = np.average(P[indices], axis=0, weights=weights)

        row = {
            "conversation_rank": conversations.index(conversation) + 1,
            "person_a_id": a,
            "person_b_id": b,
            "person_a": conversation["person_a_name"],
            "person_b": conversation["person_b_name"],
            "pairwise_email_count": conversation["total_emails"],
            "usable_text_emails": len(entries),
            "a_to_b": conversation["a_to_b"],
            "b_to_a": conversation["b_to_a"],
            "conversation_score": conversation["conversation_score"],
            "reciprocity": conversation["reciprocity"],
            "avg_recipients": conversation["avg_recipients"],
            "effective_emails_in_topic_mix": float(weights.sum()),
        }

        for topic_id, value in enumerate(mean_mix):
            row[f"topic_{topic_id}"] = float(value)
            long_rows.append({
                "conversation_rank": row["conversation_rank"],
                "person_a": row["person_a"],
                "person_b": row["person_b"],
                "usable_text_emails": len(entries),
                "topic_id": topic_id,
                "mean_topic_weight": float(value),
                "percentage": float(value * 100),
            })

        wide_rows.append(row)

    return wide_rows, long_rows, pair_emails


# ==================================================
# EXPORTS
# ==================================================

def write_csv(path, rows):
    if not rows:
        print(f"  No rows to write: {path.name}")
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def export_topic_terms(H, terms):
    rows = []
    for topic_id, topic in enumerate(H):
        indices = topic.argsort()[-TOP_TERMS:][::-1]
        for rank, idx in enumerate(indices, start=1):
            rows.append({
                "topic_id": topic_id,
                "rank": rank,
                "term": terms[idx],
                "weight": float(topic[idx]),
            })
    write_csv(OUTPUT_DIR / "topic_terms.csv", rows)


def export_representative_emails(W, metadata):
    rows = []
    for topic_id in range(W.shape[1]):
        indices = np.argsort(W[:, topic_id])[-REPRESENTATIVE_EMAILS:][::-1]
        for rank, idx in enumerate(indices, start=1):
            item = metadata[idx]
            rows.append({
                "topic_id": topic_id,
                "rank": rank,
                "score": float(W[idx, topic_id]),
                "email_id": item["email_id"],
                "date": item["date"],
                "sender_id": item["sender_id"],
                "sender_name": item["sender_name"],
                "preview": (item["body"] or "").replace("\n", " ")[:300],
            })
    write_csv(OUTPUT_DIR / "representative_emails.csv", rows)


def export_conversation_emails(conversations, pair_emails, metadata, email_index):
    metadata_by_index = metadata
    rows = []

    for rank, conversation in enumerate(conversations, start=1):
        pair = (
            min(conversation["person_a"], conversation["person_b"]),
            max(conversation["person_a"], conversation["person_b"]),
        )
        for idx, weight in pair_emails.get(pair, []):
            item = metadata_by_index[idx]
            rows.append({
                "conversation_rank": rank,
                "person_a": conversation["person_a_name"],
                "person_b": conversation["person_b_name"],
                "email_id": item["email_id"],
                "date": item["date"],
                "sender": item["sender_name"],
                "broadcast_weight": weight,
                "preview": (item["body"] or "").replace("\n", " ")[:300],
            })

    write_csv(OUTPUT_DIR / "conversation_emails.csv", rows)


def export_matrices(W, P, H, vectorizer, metadata):
    np.savez_compressed(
        OUTPUT_DIR / "conversation_nmf_matrices.npz",
        W=W,
        P=P,
        H=H,
        vocabulary=vectorizer.get_feature_names_out(),
        email_ids=np.array([m["email_id"] for m in metadata]),
    )


# ==================================================
# MAIN
# ==================================================

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Connecting to database...")
    with sqlite3.connect(DB_PATH) as conn:
        print("Selecting top conversations...")
        conversations = load_top_conversations(conn)
        edge_rows = load_conversation_email_edges(conn)
        rows = load_global_emails(conn)

    print(f"Selected {len(conversations)} conversations.")
    for rank, c in enumerate(conversations, start=1):
        print(
            f"  {rank:2}. {c['person_a_name']} <-> {c['person_b_name']} "
            f"| score={c['conversation_score']:.2f} "
            f"| emails={c['total_emails']}"
        )

    print(f"\nLoaded {len(rows):,} emails for the global topic model.")

    print("\nLoading spaCy model...")
    nlp = spacy.load("en_core_web_sm", disable=["ner", "parser"])

    print("\nPreprocessing global corpus...")
    documents, metadata = preprocess_emails(rows, nlp)
    print(f"Usable emails: {len(documents):,}")

    if len(documents) < N_TOPICS:
        raise RuntimeError(f"Only {len(documents)} usable emails for {N_TOPICS} topics.")

    print("\nBuilding global TF-IDF...")
    X, vectorizer = build_tfidf(documents)
    if min(X.shape) < N_TOPICS:
        raise RuntimeError(f"TF-IDF matrix dimensions {X.shape} are insufficient.")

    print("\nFitting global NMF...")
    model, W, H = fit_nmf(X)
    P = normalize_topic_weights(W)

    email_index = {item["email_id"]: idx for idx, item in enumerate(metadata)}

    print("\nCalculating conversation topic mixtures...")
    mix_rows, mix_long_rows, pair_emails = calculate_conversation_mixes(
        conversations, edge_rows, email_index, P
    )

    print("\nExporting results...")
    terms = vectorizer.get_feature_names_out()
    export_topic_terms(H, terms)
    export_representative_emails(W, metadata)
    write_csv(OUTPUT_DIR / "conversation_topic_mix.csv", mix_rows)
    write_csv(OUTPUT_DIR / "conversation_topic_mix_long.csv", mix_long_rows)
    export_conversation_emails(conversations, pair_emails, metadata, email_index)
    export_matrices(W, P, H, vectorizer, metadata)

    # Save the selected conversation ranking as a separate reference table.
    write_csv(
        OUTPUT_DIR / "top_conversations.csv",
        [
            {
                "rank": rank,
                **conversation,
            }
            for rank, conversation in enumerate(conversations, start=1)
        ],
    )

    print("\nDone.")
    print(f"Results saved in: {OUTPUT_DIR}")
    print("Key file: conversation_topic_mix.csv")


if __name__ == "__main__":
    main()
