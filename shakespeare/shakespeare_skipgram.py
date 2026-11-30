"""Train skip-gram word embeddings on the tiny Shakespeare corpus.

The training pairs are produced exclusively with
``tensorflow.keras.preprocessing.sequence.skipgrams`` (window size 2 by
default).  Negative contexts are drawn with TensorFlow's log-uniform
candidate sampler.  No ``gensim`` / ``Word2Vec`` implementation is used.
"""

from __future__ import annotations

import argparse
import re
import string
from collections import Counter
from pathlib import Path

import numpy as np
import tensorflow as tf
import tqdm
from tensorflow.keras import layers

try:
    from tensorflow.keras.preprocessing.sequence import (
        make_sampling_table,
        skipgrams,
    )
except ImportError:
    try:
        from keras._tf_keras.keras.preprocessing.sequence import (
            make_sampling_table,
            skipgrams,
        )
    except ImportError:
        from keras.src.legacy.preprocessing.sequence import (
            make_sampling_table,
            skipgrams,
        )


PAD_INDEX = 0
UNK_INDEX = 1
PAD_TOKEN = ""
UNK_TOKEN = "[UNK]"
PUNCTUATION_TABLE = str.maketrans("", "", string.punctuation)
WHITESPACE_RE = re.compile(r"\s+")


def read_lines(path: Path) -> list[str]:
    """Read non-empty lines from a text corpus."""
    with path.open(encoding="utf-8") as corpus:
        return [line.strip() for line in corpus if line.strip()]


def tokenize(text: str) -> list[str]:
    """Lowercase a line and remove punctuation, mirroring the lab notebook."""
    normalized = text.lower().translate(PUNCTUATION_TABLE)
    return [token for token in WHITESPACE_RE.split(normalized) if token]


def build_vocabulary(
    tokenized_lines: list[list[str]], max_tokens: int, min_count: int
) -> list[str]:
    """Build a frequency-ordered vocabulary with padding and OOV entries."""
    counts = Counter(token for line in tokenized_lines for token in line)
    candidates = [
        (token, count) for token, count in counts.items() if count >= min_count
    ]
    candidates.sort(key=lambda item: (-item[1], item[0]))

    vocabulary = [PAD_TOKEN, UNK_TOKEN]
    for token, _ in candidates:
        if len(vocabulary) >= max_tokens:
            break
        vocabulary.append(token)
    return vocabulary


def encode_lines(
    tokenized_lines: list[list[str]], vocabulary: list[str]
) -> list[list[int]]:
    """Map tokens to vocabulary indices, keeping the original line lengths."""
    word_to_index = {token: index for index, token in enumerate(vocabulary)}
    return [
        [word_to_index.get(token, UNK_INDEX) for token in line]
        for line in tokenized_lines
    ]


def generate_training_data(
    sequences: list[list[int]],
    vocabulary_size: int,
    window_size: int,
    num_ns: int,
    seed: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Create skip-gram pairs plus negative samples for every sequence."""
    sampling_table = make_sampling_table(vocabulary_size)
    tf.random.set_seed(seed)

    targets: list[int] = []
    context_chunks: list[np.ndarray] = []
    label_chunks: list[np.ndarray] = []
    positive_label = np.concatenate(([1], np.zeros(num_ns, dtype=np.float32)))

    for sequence in tqdm.tqdm(sequences, desc="Generating skip-grams"):
        if len(sequence) < 2:
            continue

        positive_skip_grams, _ = skipgrams(
            sequence,
            vocabulary_size=vocabulary_size,
            window_size=window_size,
            negative_samples=0,
            shuffle=False,
            sampling_table=sampling_table,
        )

        for target_word, context_word in positive_skip_grams:
            context_class = tf.constant([[context_word]], dtype=tf.int64)
            negative_candidates, _, _ = tf.random.log_uniform_candidate_sampler(
                true_classes=context_class,
                num_true=1,
                num_sampled=num_ns,
                unique=True,
                range_max=vocabulary_size,
                seed=seed,
                name="negative_sampling",
            )

            contexts = np.concatenate(
                ([context_word], negative_candidates.numpy()), axis=0
            )
            targets.append(target_word)
            context_chunks.append(contexts)
            label_chunks.append(positive_label)

    if not context_chunks:
        raise ValueError("No skip-gram pairs were generated from the corpus.")

    return (
        np.asarray(targets, dtype=np.int32),
        np.stack(context_chunks).astype(np.int32),
        np.stack(label_chunks).astype(np.float32),
    )


def build_model(
    vocabulary_size: int, embedding_dim: int, num_ns: int
) -> tf.keras.Model:
    """Build the skip-gram with negative sampling architecture."""
    target_input = layers.Input(shape=(), dtype="int64", name="target")
    context_input = layers.Input(
        shape=(num_ns + 1,), dtype="int64", name="context"
    )

    target_embedding = layers.Embedding(
        vocabulary_size, embedding_dim, name="target_embedding"
    )
    context_embedding = layers.Embedding(
        vocabulary_size, embedding_dim, name="context_embedding"
    )

    target_vector = target_embedding(target_input)
    context_vectors = context_embedding(context_input)
    logits = tf.keras.ops.einsum("be,bce->bc", target_vector, context_vectors)

    return tf.keras.Model(
        inputs=[target_input, context_input], outputs=logits
    )


def make_dataset(
    targets: np.ndarray,
    contexts: np.ndarray,
    labels: np.ndarray,
    batch_size: int,
    seed: int,
) -> tf.data.Dataset:
    """Wrap the generated examples in a shuffled, batched dataset."""
    dataset = tf.data.Dataset.from_tensor_slices(((targets, contexts), labels))
    dataset = dataset.shuffle(
        min(len(targets), 10_000), seed=seed, reshuffle_each_iteration=True
    )
    dataset = dataset.batch(batch_size)
    return dataset.cache().prefetch(tf.data.AUTOTUNE)


def save_embeddings(
    output_dir: Path,
    vocabulary: list[str],
    embeddings: np.ndarray,
    sequences: list[list[int]],
    raw_lines: list[str],
) -> None:
    """Write word vectors, line vectors, metadata and projector files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    np.save(output_dir / "word_vectors.npy", embeddings)

    with (output_dir / "vectors.tsv").open("w", encoding="utf-8") as vectors_file:
        for index, vector in enumerate(embeddings):
            if index == PAD_INDEX:
                continue
            vectors_file.write(
                "\t".join(f"{value:.6f}" for value in vector) + "\n"
            )

    with (output_dir / "metadata.tsv").open("w", encoding="utf-8") as metadata_file:
        for index, token in enumerate(vocabulary):
            if index == PAD_INDEX:
                continue
            metadata_file.write(token + "\n")

    with (output_dir / "vocabulary.txt").open("w", encoding="utf-8") as vocab_file:
        for index, token in enumerate(vocabulary):
            vocab_file.write(f"{index}\t{token}\n")

    line_vectors = np.zeros(
        (len(sequences), embeddings.shape[1]), dtype=np.float32
    )
    for line_index, sequence in enumerate(sequences):
        token_indices = [token for token in sequence if token != PAD_INDEX]
        if token_indices:
            line_vectors[line_index] = embeddings[token_indices].mean(axis=0)

    np.save(output_dir / "line_vectors.npy", line_vectors)
    np.savetxt(
        output_dir / "line_vectors.tsv", line_vectors, delimiter="\t", fmt="%.6f"
    )

    with (output_dir / "line_metadata.tsv").open("w", encoding="utf-8") as line_file:
        for line_index, text in enumerate(raw_lines):
            label = " ".join(text.split())
            line_file.write(f"{line_index}\t{label}\n")


def train(args: argparse.Namespace) -> None:
    line_pairs = [(line, tokenize(line)) for line in read_lines(args.input)]
    line_pairs = [(line, tokens) for line, tokens in line_pairs if tokens]
    raw_lines = [line for line, _ in line_pairs]
    tokenized_lines = [tokens for _, tokens in line_pairs]

    vocabulary = build_vocabulary(
        tokenized_lines, max_tokens=args.vocab_size, min_count=args.min_count
    )
    vocabulary_size = len(vocabulary)
    sequences = encode_lines(tokenized_lines, vocabulary)

    targets, contexts, labels = generate_training_data(
        sequences=sequences,
        vocabulary_size=vocabulary_size,
        window_size=args.window,
        num_ns=args.num_ns,
        seed=args.seed,
    )
    print(f"Lines          : {len(sequences):,}")
    print(f"Vocabulary     : {vocabulary_size:,}")
    print(f"Positive pairs : {len(targets):,}")
    print(f"Training rows  : {len(targets):,}")
    print(f"Context pairs  : {len(targets) * (args.num_ns + 1):,}")

    dataset = make_dataset(
        targets, contexts, labels, batch_size=args.batch_size, seed=args.seed
    )

    model = build_model(vocabulary_size, args.vector_size, args.num_ns)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(),
        loss=tf.keras.losses.CategoricalCrossentropy(from_logits=True),
        metrics=[tf.keras.metrics.CategoricalAccuracy(name="accuracy")],
    )
    model.summary()

    model.fit(dataset, epochs=args.epochs, verbose=2)

    embeddings = model.get_layer("target_embedding").get_weights()[0]
    save_embeddings(
        output_dir=args.output_dir,
        vocabulary=vocabulary,
        embeddings=embeddings,
        sequences=sequences,
        raw_lines=raw_lines,
    )
    model.save(args.output_dir / "skipgram_model.keras")

    print(f"Word vectors   : {embeddings.shape}")
    print(f"Output directory: {args.output_dir.resolve()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Train skip-gram embeddings with TensorFlow skipgrams on the "
            "tiny Shakespeare corpus."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).with_name("tinyshakespeare.txt"),
        help="Path to the Shakespeare text corpus.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).with_name("shakespeare_skipgram_output"),
        help="Directory where vectors and model files are saved.",
    )
    parser.add_argument(
        "--vector-size", type=int, default=128, help="Embedding dimension."
    )
    parser.add_argument(
        "--window", type=int, default=2, help="Skip-gram half-window size."
    )
    parser.add_argument(
        "--num-ns", type=int, default=4, help="Negative samples per context."
    )
    parser.add_argument(
        "--vocab-size", type=int, default=4096, help="Maximum vocabulary size."
    )
    parser.add_argument(
        "--min-count", type=int, default=1, help="Minimum token frequency."
    )
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


if __name__ == "__main__":
    train(parse_args())
