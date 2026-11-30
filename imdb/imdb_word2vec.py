"""Train Word2Vec vectors from the IMDB Dataset.csv archive."""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from gensim.models import Word2Vec


HTML_RE = re.compile(r"<[^>]+>")
NON_LETTER_RE = re.compile(r"[^a-zA-Z']+")


def tokenize(text: str) -> list[str]:
    """Convert one review into lowercase word tokens."""
    text = HTML_RE.sub(" ", str(text).lower())
    text = NON_LETTER_RE.sub(" ", text)
    return [token for token in text.split() if len(token) > 1]


def read_reviews(archive_path: Path) -> pd.DataFrame:
    """Read the CSV contained in the ZIP archive."""
    with zipfile.ZipFile(archive_path) as archive:
        csv_names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if not csv_names:
            raise FileNotFoundError("The archive does not contain a CSV file.")
        with archive.open(csv_names[0]) as csv_file:
            dataframe = pd.read_csv(csv_file)

    required_columns = {"review", "sentiment"}
    missing = required_columns.difference(dataframe.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    return dataframe


def average_review_vector(tokens: list[str], model: Word2Vec) -> np.ndarray:
    """Represent a review by the mean of its in-vocabulary word vectors."""
    vectors = [model.wv[token] for token in tokens if token in model.wv]
    if not vectors:
        return np.zeros(model.vector_size, dtype=np.float32)
    return np.mean(vectors, axis=0).astype(np.float32)


def train(
    archive_path: Path,
    output_dir: Path,
    vector_size: int,
    window: int,
    min_count: int,
    epochs: int,
    workers: int,
) -> None:
    dataframe = read_reviews(archive_path)
    tokenized_reviews = dataframe["review"].map(tokenize).tolist()

    model = Word2Vec(
        sentences=tokenized_reviews,
        vector_size=vector_size,
        window=window,
        min_count=min_count,
        workers=workers,
        sg=1,
        epochs=epochs,
        seed=42,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    model.save(str(output_dir / "imdb_word2vec.model"))
    model.wv.save(str(output_dir / "imdb_word_vectors.kv"))
    model.wv.save_word2vec_format(
        str(output_dir / "imdb_word_vectors.txt"), binary=False
    )

    document_vectors = np.vstack(
        [average_review_vector(tokens, model) for tokens in tokenized_reviews]
    )
    np.save(output_dir / "imdb_document_vectors.npy", document_vectors)
    pd.DataFrame(document_vectors).to_csv(
        output_dir / "imdb_document_vectors.tsv",
        sep="\t",
        index=False,
        header=False,
    )

    labels = dataframe["sentiment"].map({"positive": 1, "negative": 0}).to_numpy()
    np.save(output_dir / "imdb_labels.npy", labels)
    metadata = pd.DataFrame(
        {
            "review_id": np.arange(len(dataframe)),
            "sentiment": dataframe["sentiment"],
        }
    )
    metadata.to_csv(output_dir / "imdb_vector_metadata.csv", index=False)
    metadata.to_csv(output_dir / "imdb_vector_metadata.tsv", sep="\t", index=False)

    print(f"Reviews: {len(dataframe):,}")
    print(f"Vocabulary: {len(model.wv):,}")
    print(f"Word vector shape: ({len(model.wv):,}, {vector_size})")
    print(f"Document vector shape: {document_vectors.shape}")
    print(f"TSV vectors: {output_dir / 'imdb_document_vectors.tsv'}")
    print(f"TSV metadata: {output_dir / 'imdb_vector_metadata.tsv'}")
    print(f"Output directory: {output_dir.resolve()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train Word2Vec on the IMDB review dataset."
    )
    parser.add_argument(
        "--archive",
        type=Path,
        default=Path("IMDB Dataset.csv.zip"),
        help="Path to the ZIP archive containing the IMDB CSV.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("imdb_word2vec_output"),
        help="Directory where vectors and model files are saved.",
    )
    parser.add_argument("--vector-size", type=int, default=128)
    parser.add_argument("--window", type=int, default=5)
    parser.add_argument("--min-count", type=int, default=2)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Number of training workers; reduce to 1 for deterministic training.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train(
        archive_path=args.archive,
        output_dir=args.output_dir,
        vector_size=args.vector_size,
        window=args.window,
        min_count=args.min_count,
        epochs=args.epochs,
        workers=args.workers,
    )
