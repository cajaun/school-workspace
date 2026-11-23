import unittest

import numpy as np

from digit_data import flatten_images, filter_binary_digits, normalize_images
from digit_models import gradient_calc, gradient_step, loss_fn, model_predict, sigmoid


class DigitDataTests(unittest.TestCase):
    def test_filter_keeps_zero_and_one(self):
        images = np.arange(20).reshape(5, 2, 2)
        labels = np.array([0, 2, 1, 3, 0])
        filtered_images, filtered_labels = filter_binary_digits(images, labels)
        self.assertEqual(len(filtered_images), 3)
        np.testing.assert_array_equal(filtered_labels, np.array([0, 1, 0], dtype=np.float32))

    def test_normalize_and_flatten(self):
        images = np.array([[[0, 255], [128, 64]]], dtype=np.uint8)
        normalized = normalize_images(images)
        flattened = flatten_images(normalized)
        self.assertEqual(flattened.shape, (1, 4))
        self.assertAlmostEqual(float(flattened[0, 1]), 1.0)


class LogisticModelTests(unittest.TestCase):
    def test_manual_logistic_step_reduces_loss(self):
        features = np.array([[0.0], [1.0], [2.0], [3.0]])
        targets = np.array([0.0, 0.0, 1.0, 1.0])
        weights = np.zeros((1, 1))
        bias = np.zeros(1)
        before = loss_fn(targets, model_predict(weights, bias, features))
        predictions = model_predict(weights, bias, features)
        dl_dw, dl_db = gradient_calc(predictions, targets, features)
        weights, bias = gradient_step(weights, bias, dl_dw, dl_db, alpha=1.0)
        after = loss_fn(targets, model_predict(weights, bias, features))
        self.assertLess(after, before)

    def test_sigmoid_is_bounded(self):
        values = sigmoid(np.array([-100.0, 0.0, 100.0]))
        self.assertTrue(np.all(values >= 0))
        self.assertTrue(np.all(values <= 1))


if __name__ == "__main__":
    unittest.main()
