"""Data preparation helpers for the binary MNIST classifier"""

from __future__ import annotations

import numpy as np


def filter_binary_digits(images: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Keep only the zero and one classes used by the assignment"""
    image_array = np.asarray(images)
    label_array = np.asarray(labels)
    if image_array.shape[0] != label_array.shape[0]:
        raise ValueError("images and labels must contain the same number of examples")

    # keep the two classes that match the assignment target
    mask = np.isin(label_array, (0, 1))
    return image_array[mask], label_array[mask].astype(np.float32)


def normalize_images(images: np.ndarray) -> np.ndarray:
    """Scale byte-valued pixels to the range used by the optimizer"""
    image_array = np.asarray(images, dtype=np.float32)
    if image_array.size and (image_array.min() < 0 or image_array.max() > 255):
        raise ValueError("pixel values must fall between 0 and 255")

    # scale pixels so gradient updates use comparable units
    return image_array / 255.0


def flatten_images(images: np.ndarray) -> np.ndarray:
    """Convert each image into one row of model features"""
    image_array = np.asarray(images, dtype=np.float32)
    if image_array.ndim < 2:
        raise ValueError("images must include a sample dimension and pixel dimensions")

    # flatten each image into the feature row expected by dense layers
    return image_array.reshape(image_array.shape[0], -1)


def prepare_binary_data(
    train_images: np.ndarray,
    train_labels: np.ndarray,
    test_images: np.ndarray,
    test_labels: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Filter, normalize, and flatten both MNIST splits"""
    train_images, train_labels = filter_binary_digits(train_images, train_labels)
    test_images, test_labels = filter_binary_digits(test_images, test_labels)
    train_images = flatten_images(normalize_images(train_images))
    test_images = flatten_images(normalize_images(test_images))
    return train_images, train_labels, test_images, test_labels
