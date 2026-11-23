"""Model helpers for the binary digit classifier"""

from __future__ import annotations

import numpy as np


def sigmoid(values: np.ndarray) -> np.ndarray:
    """Map scores to stable probabilities between zero and one"""
    values = np.asarray(values, dtype=np.float64)
    result = np.empty_like(values)
    positive = values >= 0
    result[positive] = 1.0 / (1.0 + np.exp(-values[positive]))
    exp_values = np.exp(values[~positive])
    result[~positive] = exp_values / (1.0 + exp_values)
    return result


def model_predict(weights: np.ndarray, bias: np.ndarray, features: np.ndarray) -> np.ndarray:
    """Return sigmoid predictions for a batch of flattened images"""
    weights = np.asarray(weights, dtype=np.float64)
    features = np.asarray(features, dtype=np.float64)
    if weights.ndim == 1:
        weights = weights.reshape(1, -1)
    if weights.shape[0] != 1 or features.ndim != 2 or features.shape[1] != weights.shape[1]:
        raise ValueError("weights and features have incompatible shapes")

    bias_value = float(np.asarray(bias, dtype=np.float64).reshape(-1)[0])
    scores = features @ weights.T + bias_value
    return sigmoid(scores).reshape(-1)


def loss_fn(targets: np.ndarray, predictions: np.ndarray) -> float:
    """Measure binary cross-entropy with clipped probabilities"""
    targets = np.asarray(targets, dtype=np.float64).reshape(-1)
    predictions = np.asarray(predictions, dtype=np.float64).reshape(-1)
    if targets.shape != predictions.shape:
        raise ValueError("targets and predictions must have the same shape")

    clipped = np.clip(predictions, 1e-7, 1.0 - 1e-7)
    return float(-np.mean(targets * np.log(clipped) + (1.0 - targets) * np.log1p(-clipped)))


def gradient_calc(
    predictions: np.ndarray,
    targets: np.ndarray,
    features: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Calculate the weight and bias gradients for one mini-batch"""
    predictions = np.asarray(predictions, dtype=np.float64).reshape(-1)
    targets = np.asarray(targets, dtype=np.float64).reshape(-1)
    features = np.asarray(features, dtype=np.float64)
    if features.ndim != 2 or len(features) != len(targets) or len(predictions) != len(targets):
        raise ValueError("batch arrays have incompatible shapes")

    errors = (predictions - targets).reshape(-1, 1)
    dl_dw = (errors.T @ features) / len(features)
    dl_db = np.array([errors.mean()])
    return dl_dw, dl_db


def gradient_step(
    weights: np.ndarray,
    bias: np.ndarray,
    dl_dw: np.ndarray,
    dl_db: np.ndarray,
    alpha: float = 0.01,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply one gradient-descent update"""
    if alpha <= 0:
        raise ValueError("alpha must be positive")
    return weights - alpha * dl_dw, bias - alpha * dl_db


def build_dense_classifier(input_dim: int = 784, hidden_units: tuple[int, ...] = (128, 64)):
    """Create a dense TensorFlow classifier with a binary output"""
    import tensorflow as tf

    if input_dim <= 0 or not hidden_units or any(units <= 0 for units in hidden_units):
        raise ValueError("input_dim and hidden layer sizes must be positive")

    model = tf.keras.Sequential(name="binary_digit_classifier")
    model.add(tf.keras.layers.Input(shape=(input_dim,)))
    for units in hidden_units:
        model.add(tf.keras.layers.Dense(units, activation="relu"))
    model.add(tf.keras.layers.Dense(1, activation="sigmoid"))
    return model


def build_cnn_classifier():
    """Create a convolutional classifier for the optional extension"""
    import tensorflow as tf

    model = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=(28, 28, 1)),
            tf.keras.layers.Conv2D(32, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(64, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Flatten(),
            tf.keras.layers.Dense(64, activation="relu"),
            tf.keras.layers.Dense(1, activation="sigmoid"),
        ],
        name="binary_digit_cnn",
    )
    return model


def compile_binary_classifier(model, learning_rate: float = 0.01) -> None:
    """Compile a classifier with the loss required for binary labels"""
    import tensorflow as tf

    if learning_rate <= 0:
        raise ValueError("learning_rate must be positive")
    model.compile(
        optimizer=tf.keras.optimizers.SGD(learning_rate=learning_rate),
        loss="binary_crossentropy",
        metrics=["accuracy"],
    )
